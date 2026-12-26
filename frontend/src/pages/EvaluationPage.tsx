import { useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Badge } from "../components/Badge";
import { ConfusionMatrix } from "../components/ConfusionMatrix";
import { EmptyState } from "../components/EmptyState";
import { ErrorBanner } from "../components/ErrorBanner";
import { Spinner } from "../components/Spinner";
import { StatCard } from "../components/StatCard";
import { useEvaluation } from "../hooks/useEvaluation";
import type { ModelMetrics } from "../types";
import { formatPercent, formatSeconds } from "../utils/format";

type SortKey =
  | "display_name"
  | "accuracy"
  | "precision"
  | "recall"
  | "f1"
  | "roc_auc"
  | "training_time";

const COLUMNS: { key: SortKey; label: string }[] = [
  { key: "display_name", label: "Model" },
  { key: "accuracy", label: "Accuracy" },
  { key: "precision", label: "Precision" },
  { key: "recall", label: "Recall" },
  { key: "f1", label: "F1" },
  { key: "roc_auc", label: "ROC-AUC" },
  { key: "training_time", label: "Train time" },
];

function sortRows(
  rows: ModelMetrics[],
  key: SortKey,
  direction: "asc" | "desc"
): ModelMetrics[] {
  const factor = direction === "asc" ? 1 : -1;
  return [...rows].sort((a, b) => {
    const left = a[key];
    const right = b[key];
    if (left === null || left === undefined) return 1;
    if (right === null || right === undefined) return -1;
    const leftValue = left as number | string;
    const rightValue = right as number | string;
    if (typeof leftValue === "string" && typeof rightValue === "string") {
      return leftValue.localeCompare(rightValue, "vi") * factor;
    }
    return (Number(leftValue) - Number(rightValue)) * factor;
  });
}

type ChartMetricKey = "accuracy" | "precision" | "recall" | "f1" | "roc_auc";

const CHART_METRICS: { key: ChartMetricKey; label: string }[] = [
  { key: "accuracy", label: "Accuracy" },
  { key: "precision", label: "Precision" },
  { key: "recall", label: "Recall" },
  { key: "f1", label: "F1-score" },
  { key: "roc_auc", label: "ROC-AUC" },
];

type ChartEntry = {
  model_name: string;
  name: string;
  value: number;
  deltaPp: number;
  isBest: boolean;
};

function ChartTooltip({
  active,
  payload,
  bestName,
}: {
  active?: boolean;
  payload?: { payload: ChartEntry }[];
  bestName: string;
}) {
  if (!active || !payload || payload.length === 0) return null;
  const entry = payload[0].payload;
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs shadow-md">
      <p className="font-semibold text-slate-700">{entry.name}</p>
      <p className="mt-1 text-slate-600">
        Giá trị: <strong>{formatPercent(entry.value)}</strong>
      </p>
      <p className="text-slate-600">
        {entry.isBest ? (
          <span className="font-semibold text-emerald-600">🏆 Cao nhất</span>
        ) : (
          <>
            Kém {bestName}:{" "}
            <strong className="text-rose-600">
              −{entry.deltaPp.toFixed(2)}pp
            </strong>
          </>
        )}
      </p>
    </div>
  );
}

export function EvaluationPage() {
  const { results, loading, error } = useEvaluation();
  const [sortKey, setSortKey] = useState<SortKey>("f1");
  const [sortDirection, setSortDirection] = useState<"asc" | "desc">("desc");
  const [filter, setFilter] = useState("");
  const [selectedModel, setSelectedModel] = useState<string | null>(null);
  const [chartMetric, setChartMetric] = useState<ChartMetricKey>("f1");
  const [zoomAxis, setZoomAxis] = useState(true);

  const rows = useMemo(() => {
    const filtered = (results?.models ?? []).filter((row) =>
      row.display_name.toLowerCase().includes(filter.trim().toLowerCase())
    );
    return sortRows(filtered, sortKey, sortDirection);
  }, [results, filter, sortKey, sortDirection]);

  const chartInfo = useMemo(() => {
    const entries: ChartEntry[] = (results?.models ?? [])
      .map((row) => ({ row, value: row[chartMetric] }))
      .filter(
        (item): item is { row: ModelMetrics; value: number } =>
          item.value !== null && item.value !== undefined
      )
      .sort((a, b) => b.value - a.value)
      .map((item, index, sorted) => ({
        model_name: item.row.model_name,
        name: item.row.display_name,
        value: item.value,
        deltaPp: (sorted[0].value - item.value) * 100,
        isBest: index === 0,
      }));
    if (entries.length === 0) {
      return { entries, best: null as ChartEntry | null, domain: [0, 1] as [number, number], spreadPp: 0 };
    }
    const best = entries[0].value;
    const worst = entries[entries.length - 1].value;
    const spreadPp = (best - worst) * 100;
    if (!zoomAxis) {
      return { entries, best: entries[0], domain: [0, 1] as [number, number], spreadPp };
    }
    const padding = Math.max((best - worst) * 0.25, 0.005);
    const lower = Math.max(0, Math.floor((worst - padding) * 1000) / 1000);
    const upper = Math.min(1, Math.ceil((best + padding) * 1000) / 1000);
    return {
      entries,
      best: entries[0],
      domain: (upper > lower ? [lower, upper] : [0, 1]) as [number, number],
      spreadPp,
    };
  }, [results, chartMetric, zoomAxis]);

  const chartHeight = Math.min(
    560,
    Math.max(300, chartInfo.entries.length * 38 + 70)
  );
  const chartMetricLabel =
    CHART_METRICS.find((metric) => metric.key === chartMetric)?.label ?? chartMetric;

  const selectedMetrics = useMemo(
    () => (results?.models ?? []).find((row) => row.model_name === selectedModel) ?? null,
    [results, selectedModel]
  );

  const handleSort = (key: SortKey) => {
    if (key === sortKey) {
      setSortDirection((previous) => (previous === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDirection("desc");
    }
  };

  if (loading) {
    return <Spinner label="Đang tải kết quả đánh giá..." />;
  }

  if (error) {
    return <ErrorBanner message={error} />;
  }

  if (!results || results.models.length === 0) {
    return (
      <EmptyState
        title="Chưa có kết quả evaluation"
        message="Hãy vào trang Training để huấn luyện một hoặc nhiều model trước."
      />
    );
  }

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl font-bold text-slate-800">Evaluation</h2>
        {results.best_model ? (
          <div
            data-testid="best-model-card"
            className="flex items-center gap-2 rounded-lg border border-sky-200 bg-sky-50 px-4 py-2 text-sm text-sky-700"
          >
            ⭐ Model tốt nhất: <strong>{results.best_model.display_name}</strong>
            <span className="text-sky-500">
              (F1: {formatPercent(results.best_model.f1)})
            </span>
          </div>
        ) : null}
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
        <StatCard
          label="Model đã đánh giá"
          value={`${results.models.length} / 10`}
          accent="blue"
        />
        <StatCard
          label="Tổng thời gian train"
          value={formatSeconds(results.total_training_time)}
          hint="tổng cộng tất cả model"
        />
        <StatCard
          label="Best F1"
          value={formatPercent(results.best_model?.f1 ?? null)}
          accent="ham"
        />
      </div>

      {/* Biểu đồ xếp hạng theo từng metric — trục zoom để thấy chênh lệch */}
      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h3 className="text-sm font-semibold text-slate-600">
            Xếp hạng models theo {chartMetricLabel} (cao → thấp)
          </h3>
          <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-500">
            <input
              type="checkbox"
              checked={zoomAxis}
              onChange={(event) => setZoomAxis(event.target.checked)}
              className="h-4 w-4 accent-emerald-600"
            />
            Zoom trục để thấy chênh lệch
          </label>
        </div>
        <div className="mt-3 flex flex-wrap gap-2" role="group" aria-label="Chọn metric cho biểu đồ">
          {CHART_METRICS.map((metric) => (
            <button
              key={metric.key}
              type="button"
              onClick={() => setChartMetric(metric.key)}
              aria-pressed={chartMetric === metric.key}
              className={`rounded-full border px-3 py-1 text-xs font-medium transition ${
                chartMetric === metric.key
                  ? "border-emerald-600 bg-emerald-600 text-white"
                  : "border-slate-300 bg-white text-slate-600 hover:border-emerald-500 hover:text-emerald-700"
              }`}
            >
              {metric.label}
            </button>
          ))}
        </div>
        <p className="mt-2 text-xs text-slate-400" data-testid="chart-axis-note">
          {zoomAxis ? (
            <>
              Trục X zoom từ {formatPercent(chartInfo.domain[0])} đến{" "}
              {formatPercent(chartInfo.domain[1])} để phóng to chênh lệch
              {chartInfo.best ? (
                <>
                  {" "}— best: <strong>{chartInfo.best.name}</strong> (
                  {formatPercent(chartInfo.best.value)}), chênh lệch best–worst:{" "}
                  <strong>{chartInfo.spreadPp.toFixed(2)}pp</strong>
                </>
              ) : null}
              . Hover vào từng cột để xem kém best bao nhiêu điểm phần trăm.
            </>
          ) : (
            <>
              Trục X đang để 0% → 100% nên các cột trông gần bằng nhau — bật
              “Zoom trục” để thấy chênh lệch thật.
            </>
          )}
        </p>
        <ResponsiveContainer width="100%" height={chartHeight}>
          <BarChart
            data={chartInfo.entries}
            layout="vertical"
            margin={{ top: 8, right: 64, bottom: 8, left: 8 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} />
            <XAxis
              type="number"
              domain={chartInfo.domain}
              tick={{ fontSize: 11 }}
              tickFormatter={(value: number) => `${(value * 100).toFixed(1)}%`}
            />
            <YAxis
              type="category"
              dataKey="name"
              width={168}
              tick={{ fontSize: 11 }}
            />
            <Tooltip
              content={<ChartTooltip bestName={chartInfo.best?.name ?? ""} />}
            />
            <Bar dataKey="value" radius={[0, 6, 6, 0]}>
              {chartInfo.entries.map((entry) => (
                <Cell
                  key={entry.model_name}
                  fill={entry.isBest ? "#059669" : "#0284c7"}
                  fillOpacity={entry.isBest ? 1 : 0.7}
                />
              ))}
              <LabelList
                dataKey="value"
                position="right"
                style={{ fontSize: 11, fill: "#334155" }}
                formatter={(value: unknown) =>
                  typeof value === "number" ? formatPercent(value) : ""
                }
              />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Filter */}
      <div className="mt-6">
        <input
          type="search"
          value={filter}
          onChange={(event) => setFilter(event.target.value)}
          placeholder="Lọc theo tên model..."
          aria-label="Lọc model"
          className="w-full max-w-sm rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        />
      </div>

      {/* Bảng metrics */}
      <div className="mt-4 overflow-x-auto rounded-xl border border-slate-200 bg-white">
        <table className="min-w-full divide-y divide-slate-200 text-sm" data-testid="metrics-table">
          <thead className="bg-slate-50">
            <tr>
              {COLUMNS.map((column) => (
                <th key={column.key}>
                  <button
                    type="button"
                    onClick={() => handleSort(column.key)}
                    className="px-4 py-2 text-left font-semibold text-slate-600 transition hover:text-emerald-600"
                  >
                    {column.label}
                    {sortKey === column.key
                      ? sortDirection === "asc"
                        ? " ↑"
                        : " ↓"
                      : ""}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {rows.map((row) => (
              <tr
                key={row.model_name}
                onClick={() => setSelectedModel(row.model_name)}
                className={`cursor-pointer transition ${
                  selectedModel === row.model_name ? "bg-emerald-50" : "hover:bg-slate-50"
                }`}
              >
                <td className="px-4 py-2 font-medium text-slate-700">
                  {row.display_name}
                </td>
                <td className="px-4 py-2 text-slate-600">{formatPercent(row.accuracy)}</td>
                <td className="px-4 py-2 text-slate-600">{formatPercent(row.precision)}</td>
                <td className="px-4 py-2 text-slate-600">{formatPercent(row.recall)}</td>
                <td className="px-4 py-2 font-semibold text-emerald-700">
                  {formatPercent(row.f1)}
                </td>
                <td className="px-4 py-2 text-slate-600">
                  {row.roc_auc !== null && row.roc_auc !== undefined ? (
                    formatPercent(row.roc_auc)
                  ) : (
                    <Badge tone="neutral">N/A</Badge>
                  )}
                </td>
                <td className="px-4 py-2 text-slate-600">{formatSeconds(row.training_time)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Chi tiết + confusion matrix */}
      {selectedMetrics ? (
        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
          <ConfusionMatrix metrics={selectedMetrics} />
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <h3 className="mb-3 text-sm font-semibold text-slate-600">
              Chi tiết — {selectedMetrics.display_name}
            </h3>
            <dl className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <dt className="text-slate-400">Training time</dt>
                <dd className="font-medium text-slate-700">
                  {formatSeconds(selectedMetrics.training_time)}
                </dd>
              </div>
              <div>
                <dt className="text-slate-400">Prediction time (test set)</dt>
                <dd className="font-medium text-slate-700">
                  {formatSeconds(selectedMetrics.prediction_time)}
                </dd>
              </div>
              <div>
                <dt className="text-slate-400">Mẫu train / test</dt>
                <dd className="font-medium text-slate-700">
                  {selectedMetrics.n_train_samples ?? "N/A"} /{" "}
                  {selectedMetrics.n_test_samples ?? "N/A"}
                </dd>
              </div>
              <div>
                <dt className="text-slate-400">Score method</dt>
                <dd className="font-medium text-slate-700">
                  {selectedMetrics.supports_roc_auc
                    ? selectedMetrics.roc_auc !== null
                      ? "probability"
                      : "score"
                    : "N/A"}
                </dd>
              </div>
            </dl>
          </div>
        </div>
      ) : (
        <p className="mt-4 text-sm text-slate-400">
          Nhấn vào một dòng trong bảng để xem confusion matrix và chi tiết.
        </p>
      )}
    </div>
  );
}