import { useEffect, useState } from "react";

import { errorMessage, fetchTrainingModels, predictEmail } from "../api/client";
import { Badge } from "../components/Badge";
import { EmptyState } from "../components/EmptyState";
import { ErrorBanner } from "../components/ErrorBanner";
import { Spinner } from "../components/Spinner";
import type { ModelInfo, PredictionResponse } from "../types";
import { formatPercent } from "../utils/format";

export function PredictionPage() {
  const [models, setModels] = useState<ModelInfo[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [email, setEmail] = useState("");
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [useAll, setUseAll] = useState(true);
  const [predicting, setPredicting] = useState(false);
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [predictError, setPredictError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetchTrainingModels()
      .then((data) => {
        if (!cancelled) {
          setModels(data);
          setError(null);
        }
      })
      .catch((err) => {
        if (!cancelled) setError(errorMessage(err));
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!useAll) return;
    const trained = (models ?? []).filter((model) => model.is_trained).map((model) => model.name);
    setSelected(new Set(trained));
  }, [models, useAll]);

  const toggle = (name: string) => {
    setUseAll(false);
    setSelected((previous) => {
      const next = new Set(previous);
      if (next.has(name)) {
        next.delete(name);
      } else {
        next.add(name);
      }
      return next;
    });
  };

  const handlePredict = async () => {
    if (!email.trim()) {
      setPredictError("Hãy nhập nội dung email cần phân loại");
      setResult(null);
      return;
    }
    if (selected.size === 0) {
      setPredictError("Chưa có model nào được train hoặc được chọn");
      return;
    }
    setPredicting(true);
    setPredictError(null);
    try {
      const response = await predictEmail(email, Array.from(selected));
      setResult(response);
    } catch (err) {
      setPredictError(errorMessage(err));
      setResult(null);
    } finally {
      setPredicting(false);
    }
  };

  const trainedModels = (models ?? []).filter((model) => model.is_trained);

  if (error) {
    return <ErrorBanner message={error} />;
  }

  const consensus = result?.consensus ?? { spam: 0, ham: 0 };
  const totalModels = result?.total_models ?? 0;
  const consensusLabel =
    totalModels > 0
      ? consensus.spam > consensus.ham
        ? "SPAM"
        : consensus.ham > consensus.spam
          ? "HAM"
          : "HÒA"
      : null;

  return (
    <div>
      <h2 className="mb-1 text-2xl font-bold text-slate-800">Prediction</h2>
      <p className="mb-4 text-sm text-slate-500">
        Nhập một email mới — hệ thống phân loại bằng các model đã train, không train lại.
      </p>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <label className="block text-sm font-medium text-slate-600" htmlFor="email-input">
            Nội dung email
          </label>
          <textarea
            id="email-input"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            rows={9}
            placeholder="Dán nội dung email vào đây..."
            className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-emerald-400 focus:outline-none"
          />
          <button
            type="button"
            onClick={() => void handlePredict()}
            disabled={predicting}
            className="mt-3 rounded-lg bg-emerald-600 px-6 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {predicting ? "Đang phân loại..." : "Dự đoán"}
          </button>
          {predictError ? (
            <div className="mt-3">
              <ErrorBanner message={predictError} />
            </div>
          ) : null}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-medium text-slate-600">Model sử dụng</h3>
            <label className="flex items-center gap-2 text-sm text-slate-500">
              <input
                type="checkbox"
                checked={useAll}
                onChange={(event) => setUseAll(event.target.checked)}
                className="h-4 w-4 accent-emerald-600"
              />
              Tất cả model đã train
            </label>
          </div>
          {trainedModels.length === 0 ? (
            <div className="mt-3">
              <EmptyState
                title="Chưa có model nào được train"
                message="Vào trang Training để huấn luyện model trước khi dự đoán."
              />
            </div>
          ) : (
            <div className="mt-3 grid grid-cols-1 gap-2">
              {trainedModels.map((model) => {
                const checked = selected.has(model.name);
                return (
                  <label
                    key={model.name}
                    className={`flex cursor-pointer items-center gap-3 rounded-lg border px-3 py-2 text-sm transition ${
                      checked
                        ? "border-emerald-300 bg-emerald-50"
                        : "border-slate-200 hover:border-slate-300"
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggle(model.name)}
                      aria-label={`Chọn model ${model.display_name}`}
                      className="h-4 w-4 accent-emerald-600"
                    />
                    <span className="text-slate-700">{model.display_name}</span>
                  </label>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {result ? (
        <div className="mt-6 space-y-4">
          <div
            className={`rounded-xl border p-5 ${
              consensusLabel === "SPAM"
                ? "border-red-200 bg-red-50"
                : consensusLabel === "HAM"
                  ? "border-emerald-200 bg-emerald-50"
                  : "border-slate-200 bg-white"
            }`}
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm text-slate-500">Kết quả đồng thuận</p>
                <p className="mt-1 text-3xl font-black">
                  {consensusLabel === "SPAM" ? (
                    <span className="text-spam">
                      {consensus.spam}/{totalModels} model → SPAM
                    </span>
                  ) : consensusLabel === "HAM" ? (
                    <span className="text-ham">
                      {consensus.ham}/{totalModels} model → HAM
                    </span>
                  ) : (
                    <span className="text-slate-600">HÒA — cần đánh giá thêm</span>
                  )}
                </p>
              </div>
              {consensusLabel === "SPAM" ? <Badge tone="spam">Spam</Badge> : null}
              {consensusLabel === "HAM" ? <Badge tone="ham">Ham</Badge> : null}
              {consensusLabel === "HÒA" ? <Badge tone="neutral">Hòa</Badge> : null}
            </div>
            <p className="mt-2 text-xs text-slate-400">
              Consensus chỉ là thông tin tham khảo, không phải ground truth. Model tốt nhất
              được xác định qua evaluation metrics (F1/ROC-AUC).
            </p>
          </div>

          <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
            <table className="min-w-full divide-y divide-slate-200 text-sm">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-4 py-2 text-left font-semibold text-slate-600">Model</th>
                  <th className="px-4 py-2 text-left font-semibold text-slate-600">Kết quả</th>
                  <th className="px-4 py-2 text-left font-semibold text-slate-600">Score</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {result.predictions.map((prediction) => (
                  <tr key={prediction.model_name}>
                    <td className="px-4 py-2 font-medium text-slate-700">
                      {prediction.display_name}
                    </td>
                    <td className="px-4 py-2">
                      {prediction.prediction === "spam" ? (
                        <Badge tone="spam">Spam</Badge>
                      ) : (
                        <Badge tone="ham">Ham</Badge>
                      )}
                    </td>
                    <td className="px-4 py-2 text-slate-600">
                      {prediction.score_type === "probability"
                        ? formatPercent(prediction.score)
                        : `decision: ${prediction.score.toFixed(4)}`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : null}

      {predicting ? <div className="mt-4"><Spinner label="Đang phân loại email..." /></div> : null}
    </div>
  );
}