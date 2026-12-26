import type { ModelMetrics } from "../types";

type ConfusionMatrixProps = {
  metrics: ModelMetrics;
};

function Cell({
  label,
  value,
  highlight,
}: {
  label: string;
  value: number | null;
  highlight: "tp" | "tn" | "fp" | "fn";
}) {
  const colors = {
    tp: "bg-emerald-50 border-emerald-200 text-emerald-700",
    tn: "bg-slate-50 border-slate-200 text-slate-600",
    fp: "bg-red-50 border-red-200 text-red-700",
    fn: "bg-amber-50 border-amber-200 text-amber-700",
  } as const;
  const titles = {
    tp: "True Positive — Spam đúng",
    tn: "True Negative — Ham đúng",
    fp: "False Positive — Ham bị gắn nhãn Spam",
    fn: "False Negative — Spam bị bỏ sót",
  } as const;
  return (
    <div
      className={`rounded-lg border p-3 text-center ${colors[highlight]}`}
      title={titles[highlight]}
    >
      <p className="text-xs font-semibold uppercase tracking-wide">{label}</p>
      <p className="text-xl font-bold">{value ?? "N/A"}</p>
    </div>
  );
}

export function ConfusionMatrix({ metrics }: ConfusionMatrixProps) {
  return (
    <div>
      <h3 className="mb-2 text-sm font-semibold text-slate-600">
        Confusion Matrix — {metrics.display_name}
      </h3>
      <div className="grid grid-cols-2 gap-2">
        <Cell label="TN" value={metrics.tn} highlight="tn" />
        <Cell label="FP" value={metrics.fp} highlight="fp" />
        <Cell label="FN" value={metrics.fn} highlight="fn" />
        <Cell label="TP" value={metrics.tp} highlight="tp" />
      </div>
      <p className="mt-2 text-xs text-slate-400">
        TP: spam dự đoán đúng · TN: ham dự đoán đúng · FP: ham bị nhầm thành spam · FN: spam bị bỏ sót
      </p>
    </div>
  );
}