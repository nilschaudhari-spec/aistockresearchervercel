import { useEffect, useState } from "react";

export function useWebSocket(path = "/market") {
  const [connected, setConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    const wsBase = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws";
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(`${wsBase}${path}`);
      ws.onopen = () => setConnected(true);
      ws.onclose = () => setConnected(false);
      ws.onmessage = (ev) => {
        try {
          setLastMessage(JSON.parse(ev.data));
        } catch {
          // ignore non-json frames
        }
      };
    } catch {
      setConnected(false);
    }
    return () => {
      ws?.close();
    };
  }, [path]);

  return { connected, lastMessage };
}
