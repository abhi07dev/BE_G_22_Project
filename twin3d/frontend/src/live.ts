import { live, useUI, Alert, Zone } from "./store";

function inPoly(x: number, y: number, poly: [number, number][]) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

// Browser-safe backend and WebSocket URLs (supports Vite proxy by default)
const API_BASE = (typeof import.meta !== "undefined" && (import.meta as any).env?.VITE_BACKEND_URL) || "";
const WS_BASE =
  (typeof import.meta !== "undefined" && (import.meta as any).env?.VITE_WS_URL) ||
  `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}`;

export async function loadStatic() {
  try {
    const [floor, zones, cams, alerts] = await Promise.all(
      ["floor", "zones", "cameras", "alerts"].map((p) =>
        fetch(`${API_BASE}/api/${p}`).then((r) => {
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          return r.json();
        })
      )
    );
    useUI.setState({
      floor,
      zones,
      cams: Object.fromEntries(cams.map((c: any) => [c.id, c])),
      alerts,
    });
  } catch (err) {
    console.warn("Could not load initial static metadata, retrying in 2s...", err);
    setTimeout(loadStatic, 2000);
  }
}

let activeWs: WebSocket | null = null;
let countTimer: any = null;

/** WebSocket connection to backend with auto-reconnection */
export function connect() {
  if (activeWs && (activeWs.readyState === WebSocket.OPEN || activeWs.readyState === WebSocket.CONNECTING)) {
    return; // Already connecting or connected
  }

  let delay = 500;
  const open = () => {
    const wsUrl = `${WS_BASE}/ws/live`;
    const ws = new WebSocket(wsUrl);
    activeWs = ws;

    ws.onopen = () => {
      delay = 500;
      useUI.setState({ conn: "live" });
    };

    ws.onclose = () => {
      useUI.setState({ conn: "offline" });
      setTimeout(open, delay);
      delay = Math.min(delay * 2, 8000);
    };

    ws.onerror = (e) => {
      console.warn("WebSocket error:", e);
      useUI.setState({ conn: "offline" });
    };

    ws.onmessage = (e) => {
      try {
        const m = JSON.parse(e.data);
        if (m.t === "snap") {
          const now = performance.now() / 1000;
          const restricted: Zone[] = useUI.getState().zones.filter((z) => z.type === "restricted");
          for (const [id, x, y] of m.people as [number, number, number][]) {
            const p = live.people.get(id);
            const red = restricted.some((z) => inPoly(x, y, z.polygon));
            if (p) {
              p.tx = x;
              p.ty = y;
              p.seen = now;
              p.red = red;
            } else {
              live.people.set(id, { x, y, tx: x, ty: y, seen: now, red });
            }
          }
        } else if (m.t === "cam") {
          useUI.setState((s) => {
            const prev = s.cams[m.cam] || { id: m.cam, name: m.cam, x: 0, y: 0 };
            return {
              cams: {
                ...s.cams,
                [m.cam]: { ...prev, state: m.state, fps: m.fps },
              },
            };
          });
        } else if (m.t === "alert") {
          useUI.setState((s) => ({ alerts: [m as Alert, ...s.alerts].slice(0, 100) }));
        }
      } catch (err) {
        console.error("Failed to parse websocket message:", err);
      }
    };
  };

  open();

  if (!countTimer) {
    countTimer = setInterval(() => useUI.setState({ count: live.people.size }), 500);
  }
}
