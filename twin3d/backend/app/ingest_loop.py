import asyncio
import json
import logging
from datetime import datetime, timezone

import asyncpg

from .database import pool

log = logging.getLogger("twin3d.ingest")


async def ingest_loop(r: "aioredis.Redis"):
    """Background task: read from Redis streams, store to PostgreSQL.
    
    Runs at ~10 FPS, processes per-camera tracks and persists history.
    Designed for back-pressure: if DB write lags, Redis streams buffer.
    Handles malformed messages gracefully without crashing.
    Uses consumer groups for reliable message acknowledgment.
    """
    global pool
    
    # Create Redis consumer group for acknowledgment
    try:
        await r.xgroup_create("tracks:cam01", "twin3d-ingest-group", id="0", mkstream=True)
        await r.xgroup_create("tracks:cam02", "twin3d-ingest-group", id="0", mkstream=True)
        await r.xgroup_create("tracks:cam03", "twin3d-ingest-group", id="0", mkstream=True)
        await r.xgroup_create("tracks:cam04", "twin3d-ingest-group", id="0", mkstream=True)
        log.info("Redis consumer groups created")
    except Exception:
        # Groups may already exist
        pass
    
    cursors = {"cam01": "$", "cam02": "$", "cam03": "$", "cam04": "$"}
    
    while True:
        try:
            # Read from all camera streams with 50ms block (20 FPS max)
            messages = {}
            for cam in ["cam01", "cam02", "cam03", "cam04"]:
                try:
                    msg = await r.xreadgroup(
                        "twin3d-ingest-group",
                        "consumer-1",
                        {cam: "$"},
                        count=50,
                        timeout=50
                    )
                    messages[cam] = msg
                except Exception:
                    messages[cam] = []
            
            total_processed = 0
            
            # Process each camera's messages
            for cam, msgs in messages.items():
                for stream, obj_list in msgs or []:
                    for msg_id, fields in obj_list:
                        try:
                            msg = json.loads(fields["d"])
                            objs = msg.get("objs", [])
                            
                            # Process each tracked person
                            for obj in objs:
                                await process_tracked_person(obj, cam)
                            
                            # Acknowledge message
                            await r.xack("tracks:" + cam, "twin3d-ingest-group", msg_id)
                            total_processed += 1
                            
                        except json.JSONDecodeError:
                            # Malformed message - skip but don't crash
                            log.warning(f"Malformed Redis message: {msg_id} in {cam}")
                            # NACK - don't acknowledge so it can be retried
                            # Note: In production, might want to dead-letter malformed messages
                        
                        except Exception as e:
                            # Individual message failure - don't crash the whole loop
                            log.error(f"Error processing message {msg_id} in {cam}: {e}")
                            # Don't NACK - just continue to avoid cascading failures
                    
                    # Yield CPU briefly if we processed fewer than max
                    if total_processed < 50:
                        await asyncio.sleep(0.01)
            
            # Very short wait if no messages processed
            if total_processed == 0:
                await asyncio.sleep(0.05)
                
        except asyncio.CancelledError:
            log.info("Ingest loop cancelled")
            raise
        except Exception as e:
            log.exception("Ingest loop critical error: %s", e)
            # Circuit breaker pattern: wait before retrying
            await asyncio.sleep(2)
            # Don't re-raise - keep the loop running


async def process_tracked_person(obj: dict, cam: str):
    """Process a single tracked person object and store to PostgreSQL."""
    global pool
    
    try:
        gid = obj.get("gid", obj.get("tid", 0))
        x = obj.get("x", 0.0)
        y = obj.get("y", 0.0)
        conf = obj.get("conf", 1.0)
        ts = obj.get("ts", time.time())
        frame = obj.get("frame", 0)
        
        if pool is None:
            return
        
        async with pool.acquire() as conn:
            # Insert or update person
            person_id = await conn.fetchval(
                """INSERT INTO persons (id, last_seen, floor_id, status)
                   VALUES ($1, NOW(), 'F1', 'active')
                   ON CONFLICT (id) DO UPDATE SET last_seen = NOW()
                   RETURNING id""",
                gid
            )
            
            # Insert history snapshot (2 Hz per person)
            await conn.execute(
                """INSERT INTO person_history (person_id, floor_x, floor_y, floor_id, cam_id, confidence, recorded_at)
                   VALUES ($1, $2, $3, 'F1', $4, $5, NOW())""",
                person_id, round(x, 2), round(y, 2), cam, round(conf, 2)
            )
            
    except Exception as e:
        log.error(f"DB error processing person {gid}: {e}")
        # Don't re-raise - keep the loop running


# Convenience function for standalone use
async def start_ingest_loop(r_url: str = "redis://localhost:6379/0"):
    """Start the ingest loop with Redis connection."""
    import redis.asyncio as aioredis
    r = await aioredis.from_url(r_url, decode_responses=True)
    await ingest_loop(r)