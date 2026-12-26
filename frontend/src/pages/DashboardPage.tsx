import { useState } from "react";

import { errorMessage, resetAllData } from "../api/client";
import type { PageId } from "../components/Layout";
import { StatCard } from "../components/StatCard";
import { EmptyState } from "../components/EmptyState";
import { Spinner } from "../components/Spinner";
import { ErrorBanner } from "../components/ErrorBanner";
import { useDataset } from "../hooks/useDataset";
import { useEvaluation } from "../hooks/useEvaluation";
import { formatNumber, formatPercent, formatSeconds } from "../utils/format";

type DashboardPageProps = {
  onNavigate: (page: PageId) => void;
};

export function DashboardPage({ onNavigate }: DashboardPageProps) {
  const { summary, loading: datasetLoading, error: datasetError, reload: reloadDataset } = useDataset();
  const {
    results,
    loading: evaluationLoading,
    error: evaluationError,
    reload: reloadEvaluation,
  } = useEvaluation();
  const [confirmingReset, setConfirmingReset] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [resetError, setResetError] = useState<string | null>(null);

  const handleReset = async () => {
    if (!confirmingReset) {
      setConfirmingReset(true);
      setResetError(null);
      return;
    }
    setResetting(true);
    try {
      await resetAllData();
      setConfirmingReset(false);
      await Promise.all([reloadDataset(), reloadEvaluation()]);
    } catch (err) {
      setResetError(errorMessage(err));
    } finally {
      setResetting(false);
    }
  };

  if (datasetLoading || evaluationLoading) {
    return <Spinner label="Đang tải dữ liệu..." />;
  }

  const trainedCount = results?.models.length ?? 0;
  const bestModel = results?.best_model;

  const hasData = Boolean(summary) || (results?.models.length ?? 0) > 0;

  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl font-bold text-slate-800">Dashboard</h2>
        {hasData ? (
          <div className="flex items-center gap-2">
            {confirmingReset ? (
              <>
                <span className="text-sm text-slate-500">
                  Xóa dataset + toàn bộ kết quả 10 model?
                </span>
                <button
                  type="button"
                  onClick={() => void handleReset()}
                  disabled={resetting}
                  className="rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-red-500 disabled:opacity-60"
                >
                  {resetting ? "Đang xóa..." : "Xác nhận xóa"}
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmingReset(false)}
                  disabled={resetting}
                  className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50"
                >
                  Hủy
                </button>
              </>
            ) : (
              <button
                type="button"
                onClick={() => void handleReset()}
                className="rounded-lg border border-red-200 bg-white px-4 py-2 text-sm font-medium text-red-600 transition hover:bg-red-50"
              >
                Reset dữ liệu
              </button>
            )}
          </div>
        ) : null}
      </div>
      {resetError ? <ErrorBanner message={resetError} /> : null}

      {datasetError ? (
        <EmptyState
          title="Chưa có dataset"
          message="Upload file CSV để bắt đầu quy trình huấn luyện."
        />
      ) : null}

      {datasetError || summary ? (
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          <StatCard
            label="Tổng số email"
            value={summary ? formatNumber(summary.total_rows) : "0"}
            hint={summary ? `File: ${summary.filename}` : undefined}
            accent="blue"
          />
          <StatCard
            label="Spam"
            value={summary ? formatNumber(summary.spam_count) : "0"}
            accent="spam"
          />
          <StatCard
            label="Ham"
            value={summary ? formatNumber(summary.ham_count) : "0"}
            accent="ham"
          />
          <StatCard
            label="Model đã train"
            value={`${trainedCount} / 10`}
            hint={trainedCount > 0 ? "hoàn tất" : "chưa model nào"}
          />
        </div>
      ) : null}

      <div className="mt-6">
        {evaluationError ? (
          <ErrorBanner message={evaluationError} />
        ) : results && trainedCount > 0 && bestModel ? (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <StatCard
              label="Model tốt nhất"
              value={bestModel.display_name}
              hint="xác định theo F1 (ưu tiên) + ROC-AUC"
              accent="blue"
            />
            <StatCard
              label="F1 tốt nhất"
              value={formatPercent(bestModel.f1)}
              hint={`ROC-AUC: ${formatPercent(bestModel.roc_auc)}`}
              accent="ham"
            />
            <StatCard
              label="Tổng thời gian train"
              value={formatSeconds(results.total_training_time)}
              hint="toàn bộ model đã huấn luyện"
            />
          </div>
        ) : (
          <EmptyState
            title="Chưa có kết quả training"
            message="Chọn model và bắt đầu training để xem số liệu so sánh."
          />
        )}
      </div>

      <div className="mt-6 flex flex-wrap gap-3">
        <button
          type="button"
          onClick={() => onNavigate("dataset")}
          className="rounded-lg bg-slate-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-600"
        >
          📁 Quản lý Dataset
        </button>
        <button
          type="button"
          onClick={() => onNavigate("training")}
          className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-emerald-500"
        >
          🤖 Training
        </button>
        <button
          type="button"
          onClick={() => onNavigate("evaluation")}
          className="rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-sky-500"
        >
          📈 Evaluation
        </button>
        <button
          type="button"
          onClick={() => onNavigate("prediction")}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-500"
        >
          ✉️ Dự đoán email
        </button>
      </div>
    </div>
  );
}