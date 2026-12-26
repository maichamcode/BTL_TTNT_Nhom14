import { useCallback, useEffect, useState } from "react";

import { errorMessage, fetchDatasetSummary } from "../api/client";
import type { DatasetSummary } from "../types";

export function useDataset(): {
  summary: DatasetSummary | null;
  loading: boolean;
  error: string | null;
  reload: () => Promise<void>;
} {
  const [summary, setSummary] = useState<DatasetSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchDatasetSummary();
      setSummary(data);
      setError(null);
    } catch (err) {
      setSummary(null);
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { summary, loading, error, reload };
}