import { useEffect, useState } from "react";

import { fetchHealth } from "../api/client";
import type { HealthResponse } from "../types";

const HEALTH_POLL_MS = 5000;

export function useHealth(): { health: HealthResponse | null; online: boolean } {
  const [health, setHealth] = useState<HealthResponse | null>(null);

  useEffect(() => {
    let cancelled = false;
    const check = async () => {
      try {
        const data = await fetchHealth();
        if (!cancelled) setHealth(data);
      } catch {
        if (!cancelled) setHealth(null);
      }
    };
    void check();
    const timer = window.setInterval(() => void check(), HEALTH_POLL_MS);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  return { health, online: health !== null };
}