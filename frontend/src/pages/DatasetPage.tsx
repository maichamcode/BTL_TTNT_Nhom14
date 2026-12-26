import { useRef, useState } from "react";

import { errorMessage, resetAllData, uploadDataset } from "../api/client";
import { ClassDistribution } from "../components/ClassDistribution";
import { EmptyState } from "../components/EmptyState";
import { ErrorBanner } from "../components/ErrorBanner";
import { Spinner } from "../components/Spinner";
import { StatCard } from "../components/StatCard";
import { useDataset } from "../hooks/useDataset";
import { formatNumber } from "../utils/format";

const ACCEPTED_EXTENSIONS = ".csv";

export function DatasetPage() {
  const { summary, loading, error, reload } = useDataset();
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [textColumn, setTextColumn] = useState("");
  const [labelColumn, setLabelColumn] = useState("");
  const [combineSubject, setCombineSubject] = useState(true);
  const [dragActive, setDragActive] = useState(false);
  const [confirmingReset, setConfirmingReset] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [resetMessage, setResetMessage] = useState<string | null>(null);
  const [resetError, setResetError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = async (file: File) => {
    setUploadError(null);
    if (!file.name.toLowerCase().endsWith(ACCEPTED_EXTENSIONS)) {
      setUploadError("Chỉ chấp nhận file CSV");
      return;
    }
    setUploading(true);
    try {
      await uploadDataset(
        file,
        textColumn || undefined,
        labelColumn || undefined,
        undefined,
        combineSubject
      );
      await reload();
    } catch (err) {
      setUploadError(errorMessage(err));
    } finally {
      setUploading(false);
    }
  };

  const handleReset = async () => {
    if (!confirmingReset) {
      setConfirmingReset(true);
      setResetMessage(null);
      setResetError(null);
      return;
    }
    setResetting(true);
    setResetError(null);
    try {
      await resetAllData();
      setTextColumn("");
      setLabelColumn("");
      setConfirmingReset(false);
      setResetMessage("Đã xóa dataset và kết quả training. Bạn có thể upload CSV mới để demo lại.");
      await reload();
    } catch (err) {
      setResetError(errorMessage(err));
    } finally {
      setResetting(false);
    }
  };

  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl font-bold text-slate-800">Dataset</h2>
        {summary ? (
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
      {resetMessage ? (
        <div className="mb-4 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm text-emerald-700">
          {resetMessage}
        </div>
      ) : null}
      {resetError ? <div className="mb-4"><ErrorBanner message={resetError} /></div> : null}

      <div
        className={`rounded-xl border-2 border-dashed p-6 text-center transition-colors ${
          dragActive
            ? "border-emerald-400 bg-emerald-50"
            : "border-slate-300 bg-white"
        }`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={(event) => {
          event.preventDefault();
          setDragActive(false);
          const file = event.dataTransfer.files?.[0];
          if (file) void handleFile(file);
        }}
      >
        <input
          id="dataset-csv-input"
          ref={inputRef}
          type="file"
          accept={ACCEPTED_EXTENSIONS}
          className="hidden"
          aria-label="Chọn file CSV"
          onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) void handleFile(file);
          }}
        />
        <p className="text-4xl">📂</p>
        <p className="mt-2 font-medium text-slate-600">
          Kéo thả file CSV vào đây, hoặc
        </p>
        <label
          htmlFor="dataset-csv-input"
          className="mt-3 inline-block cursor-pointer rounded-lg bg-emerald-600 px-5 py-2 text-sm font-medium text-white transition hover:bg-emerald-500"
        >
          Chọn file CSV
        </label>
        <p className="mt-3 text-xs text-slate-400">
          Tối đa 50 MB · Cột text và cột nhãn (spam/ham) sẽ tự động được phát hiện
        </p>
      </div>

      <label className="mt-3 flex items-center gap-2 text-sm text-slate-600">
        <input
          type="checkbox"
          checked={combineSubject}
          onChange={(event) => setCombineSubject(event.target.checked)}
          className="h-4 w-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
        />
        Gộp cột <strong>Subject</strong> vào nội dung email (tín hiệu spam mạnh hơn)
      </label>

      {/* Column mapping (tùy chọn ghi đè) */}
      {summary ? (
        <div className="mt-4 grid grid-cols-1 gap-4 rounded-xl border border-slate-200 bg-white p-4 md:grid-cols-2">
          <label className="block text-sm">
            <span className="font-medium text-slate-600">Cột text</span>
            <select
              value={textColumn || summary.text_column}
              onChange={(event) => setTextColumn(event.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            >
              {summary.columns.map((column) => (
                <option key={column} value={column}>
                  {column}
                </option>
              ))}
            </select>
          </label>
          <label className="block text-sm">
            <span className="font-medium text-slate-600">Cột nhãn</span>
            <select
              value={labelColumn || summary.label_column}
              onChange={(event) => setLabelColumn(event.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            >
              {summary.columns.map((column) => (
                <option key={column} value={column}>
                  {column}
                </option>
              ))}
            </select>
          </label>
          <p className="text-xs text-slate-400 md:col-span-2">
            Đã phát hiện: text = <strong>{summary.text_column}</strong>, label ={" "}
            <strong>{summary.label_column}</strong>
            {summary.subject_column ? (
              <>
                {" "}· đã gộp subject <strong>{summary.subject_column}</strong>
              </>
            ) : combineSubject ? (
              <> · không tìm thấy cột Subject, dùng riêng nội dung</>
            ) : null}
            . Có thể ghi đè trước khi upload lại.
          </p>
        </div>
      ) : null}

      {uploading ? <div className="mt-4"><Spinner label="Đang upload & validate..." /></div> : null}
      {uploadError ? <div className="mt-4"><ErrorBanner message={uploadError} /></div> : null}

      {loading ? (
        <div className="mt-6"><Spinner label="Đang tải summary..." /></div>
      ) : error ? (
        <div className="mt-6">
          <EmptyState
            title="Chưa có dataset"
            message="Chưa có dataset nào được upload. Hãy chọn một file CSV ở trên."
          />
        </div>
      ) : summary ? (
        <div className="mt-6 space-y-6">
          <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
            <StatCard label="Tổng số email" value={formatNumber(summary.total_rows)} accent="blue" />
            <StatCard label="Spam" value={formatNumber(summary.spam_count)} accent="spam" />
            <StatCard label="Ham" value={formatNumber(summary.ham_count)} accent="ham" />
            <StatCard
              label="File"
              value={summary.filename}
              hint={`Upload lúc ${summary.processed_at}`}
            />
          </div>

          <ClassDistribution
            spam={summary.spam_count}
            ham={summary.ham_count}
            total={summary.total_rows}
          />

          <div>
            <h3 className="mb-2 text-sm font-semibold text-slate-600">
              Preview ({summary.preview.length} dòng đầu)
            </h3>
            <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
              <table className="min-w-full divide-y divide-slate-200 text-sm">
                <thead className="bg-slate-50">
                  <tr>
                    {summary.columns.map((column) => (
                      <th
                        key={column}
                        className="px-4 py-2 text-left font-semibold text-slate-600"
                      >
                        {column}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {summary.preview.map((row, index) => (
                    <tr key={index}>
                      {summary.columns.map((column) => (
                        <td key={column} className="max-w-md truncate px-4 py-2 text-slate-600">
                          {row[column]}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}