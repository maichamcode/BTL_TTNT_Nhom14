type ClassDistributionProps = {
  spam: number;
  ham: number;
  total: number;
};

export function ClassDistribution({ spam, ham, total }: ClassDistributionProps) {
  if (total <= 0) return null;
  const spamPercent = Math.round((spam / total) * 100);
  const hamPercent = 100 - spamPercent;
  return (
    <div>
      <h3 className="mb-2 text-sm font-semibold text-slate-600">
        Phân bố nhãn (Spam / Ham)
      </h3>
      <div className="flex h-5 w-full overflow-hidden rounded-full bg-slate-200">
        <div
          className="flex items-center justify-center bg-red-500 text-[10px] font-bold text-white"
          style={{ width: `${spamPercent}%` }}
        >
          {spamPercent > 8 ? `${spamPercent}%` : ""}
        </div>
        <div
          className="flex items-center justify-center bg-emerald-500 text-[10px] font-bold text-white"
          style={{ width: `${hamPercent}%` }}
        >
          {hamPercent > 8 ? `${hamPercent}%` : ""}
        </div>
      </div>
      <div className="mt-2 flex gap-4 text-sm">
        <span className="text-red-600">
          Spam: <strong>{spam.toLocaleString("vi-VN")}</strong>
        </span>
        <span className="text-emerald-600">
          Ham: <strong>{ham.toLocaleString("vi-VN")}</strong>
        </span>
      </div>
    </div>
  );
}