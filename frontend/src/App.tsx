import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { Session, sessionKey } from "./api/client";
import Router from "./router";

function restore(): Session | null {
  try {
    const stored = JSON.parse(sessionStorage.getItem(sessionKey) || "null");
    if (stored?.demo) return import.meta.env.DEV ? stored : null;
    return stored?.token ? stored : null;
  } catch {
    return null;
  }
}

export default function App() {
  const [session, setSession] = useState(restore);
  const client = useQueryClient();
  const navigate = useNavigate();
  function change(next: Session | null) {
    if (next) sessionStorage.setItem(sessionKey, JSON.stringify(next));
    else sessionStorage.removeItem(sessionKey);
    client.clear();
    setSession(next);
    navigate(next ? "/" : "/login", { replace: true });
  }
  return <Router session={session} change={change} />;
}
