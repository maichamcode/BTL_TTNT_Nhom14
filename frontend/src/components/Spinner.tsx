export function Spinner({ label = "Đang tải..." }: { label?: string }) {
  return (
    <div className="flex items-center gap-2 text-slate-500">
      <span
        className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-emerald-500"
        data-testid="spinner"
      />
      <span className="text-sm">{label}</span>
    </div>
  );
}