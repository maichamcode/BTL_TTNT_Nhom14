type StatCardProps = {
  label: string;
  value: string;
  hint?: string;
  accent?: "default" | "spam" | "ham" | "blue";
};

const ACCENTS: Record<NonNullable<StatCardProps["accent"]>, string> = {
  default: "border-slate-200 bg-white",
  spam: "border-red-200 bg-red-50 text-red-700",
  ham: "border-emerald-200 bg-emerald-50 text-emerald-700",
  blue: "border-sky-200 bg-sky-50 text-sky-700",
};

export function StatCard({ label, value, hint, accent = "default" }: StatCardProps) {
  return (
    <div className={`rounded-xl border p-4 shadow-sm ${ACCENTS[accent]}`}>
      <p className="text-sm font-medium opacity-80">{label}</p>
      <p className="mt-1 text-2xl font-bold">{value}</p>
      {hint ? <p className="mt-1 text-xs opacity-70">{hint}</p> : null}
    </div>
  );
}