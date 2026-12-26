type BadgeProps = {
  children: string;
  tone: "spam" | "ham" | "neutral" | "success";
};

const TONES: Record<BadgeProps["tone"], string> = {
  spam: "bg-red-100 text-red-700 border-red-200",
  ham: "bg-emerald-100 text-emerald-700 border-emerald-200",
  neutral: "bg-slate-100 text-slate-600 border-slate-200",
  success: "bg-sky-100 text-sky-700 border-sky-200",
};

export function Badge({ children, tone }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold uppercase tracking-wide ${TONES[tone]}`}
    >
      {children}
    </span>
  );
}