import { useEffect, useRef, useState } from "react";
import { token } from "../services/api";

export type SocketUser = { id: number; name: string };
type Events = {
  onDocument: (content: string, revision: number) => void;
  onPresence: (users: SocketUser[]) => void;
  onTyping: (userId: number, active: boolean) => void;
  onError: (message: string) => void;
};

export function useDocumentSocket(id: number, events: Events) {
  const socket = useRef<WebSocket | undefined>(undefined);
  const retry = useRef<number | undefined>(undefined);
  const [status, setStatus] = useState("offline");
  const eventsRef = useRef(events);
  eventsRef.current = events;

  useEffect(() => {
    let disposed = false;
    const connect = () => {
      const base = (import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000").replace(/^http/, "ws");
      const ws = socket.current = new WebSocket(`${base}/ws/documents/${id}?token=${encodeURIComponent(token() ?? "")}`);
      ws.onopen = () => setStatus("connected");
      ws.onmessage = ({ data }) => {
        const message = JSON.parse(data);
        if (message.type === "sync_document" || message.type === "document_update") eventsRef.current.onDocument(message.content, message.revision);
        if (["sync_document", "user_joined", "user_left"].includes(message.type) && message.users) eventsRef.current.onPresence(message.users);
        if (message.type === "typing_start" || message.type === "typing_stop") eventsRef.current.onTyping(message.user_id, message.type === "typing_start");
        if (message.type === "conflict") { eventsRef.current.onDocument(message.content, message.revision); eventsRef.current.onError("A newer version was received; your editor was synchronized."); }
        if (message.type === "error") eventsRef.current.onError(message.detail ?? "WebSocket error");
      };
      ws.onclose = () => { if (!disposed) { setStatus("reconnecting"); retry.current = window.setTimeout(connect, 2000); } };
    };
    connect();
    return () => { disposed = true; window.clearTimeout(retry.current); socket.current?.close(); };
  }, [id]);
  return { status, send: (message: object) => socket.current?.readyState === WebSocket.OPEN && socket.current.send(JSON.stringify(message)) };
}
