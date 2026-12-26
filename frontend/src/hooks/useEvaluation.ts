import { useCallback, useEffect, useState } from "react";

import { errorMessage, fetchEvaluationResults } from "../api/client";
import type { EvaluationResults } from "../types";

export function useEvaluation(): {
  results: EvaluationResults | null;
  loading: boolean;
  error: string | null;
  reload: () => Promise<void>;
} {
  const [results, setResults] = useState<EvaluationResults | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchEvaluationResults();
      setResults(data);
      setError(null);
    } catch (err) {
      setResults(null);
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { results, loading, error, reload };
}