import { useEffect, useState } from "react";

import { errorMessage, fetchTrainingStatus } from "../api/client";
import type { TrainingStatus } from "../types";

const POLL_INTERVAL_MS = 1500;

export function useTrainingStatus(runId: string | null): {
  status: TrainingStatus | null;
  error: string | null;
} {
  const [status, setStatus] = useState<TrainingStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!runId) return;

    let cancelled = false;
    let timer = 0;

    const poll = async () => {
      try {
        const data = await fetchTrainingStatus(runId);
        if (cancelled) return;
        setStatus(data);
        if (data.status === "queued" || data.status === "running") {
          timer = window.setTimeout(() => void poll(), POLL_INTERVAL_MS);
        }
      } catch (err) {
        if (!cancelled) setError(errorMessage(err));
      }
    };

    void poll();
    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [runId]);

  return { status, error };
}