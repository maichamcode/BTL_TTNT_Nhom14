import { useEffect, useState } from "react";

import { errorMessage, fetchTrainingModels, startTraining } from "../api/client";
import { ErrorBanner } from "../components/ErrorBanner";
import { EmptyState } from "../components/EmptyState";
import { ProgressBar } from "../components/ProgressBar";
import { Spinner } from "../components/Spinner";
import { useTrainingStatus } from "../hooks/useTraining";
import type { ModelInfo } from "../types";

const STATUS_LABEL: Record<string, string> = {
  queued: "Đang chờ xếp hàng",
  running: "Đang training",
  completed: "Hoàn tất",
  failed: "Thất bại",
};

export function TrainingPage() {
  const [models, setModels] = useState<ModelInfo[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [runId, setRunId] = useState<string | null>(null);
  const [runModels, setRunModels] = useState<string[] | null>(null);
  const [startError, setStartError] = useState<string | null>(null);
  const { status } = useTrainingStatus(runId);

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
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const toggle = (name: string) => {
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

  const selectAll = () => {
    if (!models) return;
    setSelected(new Set(models.map((model) => model.name)));
  };

  const clearAll = () => {
    setSelected(new Set());
  };

  const handleStart = async () => {
    if (selected.size === 0) {
      setStartError("Hãy chọn ít nhất một model");
      return;
    }
    setStartError(null);
    setRunId(null);
    setRunModels(null);
    try {
      const response = await startTraining(Array.from(selected));
      setRunModels(Array.from(selected));
      setRunId(response.run_id);
    } catch (err) {
      setStartError(errorMessage(err));
    }
  };

  // Tải lại danh sách model khi training xong để cập nhật cờ "đã train".
  useEffect(() => {
    if (status?.status !== "completed") return;
    let cancelled = false;
    fetchTrainingModels()
      .then((data) => {
        if (!cancelled) setModels(data);
      })
      .catch(() => {
        // Giữ danh sách cũ nếu refresh thất bại; trạng thái run vẫn hiển thị.
      });
    return () => {
      cancelled = true;
    };
  }, [status?.status, runId]);

  if (loading && models === null) {
    return <Spinner label="Đang tải danh sách model..." />;
  }

  const isTrainingActive =
    status !== null && (status.status === "queued" || status.status === "running");

  const displayNameOf = (name: string) =>
    models?.find((model) => model.name === name)?.display_name ?? name;

  // Trạng thái từng model trong run hiện tại. Backend train tuần tự đúng
  // thứ tự đã chọn nên model đứng trước current_model là đã xong.
  const runStateOf = (name: string): "done" | "running" | "queued" | "failed" | null => {
    if (!status || !runModels || !runModels.includes(name)) return null;
    if (status.status === "completed") return "done";
    if (status.status === "failed") {
      if (status.current_model === name) return "failed";
      return runModels.indexOf(name) < status.completed_models ? "done" : "queued";
    }
    const currentOrder = status.current_model
      ? runModels.indexOf(status.current_model)
      : -1;
    if (currentOrder >= 0) {
      const order = runModels.indexOf(name);
      if (order < currentOrder) return "done";
      if (order === currentOrder) return "running";
      return "queued";
    }
    return runModels.indexOf(name) < status.completed_models ? "done" : "queued";
  };

  return (
    <div>
      <h2 className="mb-4 text-2xl font-bold text-slate-800">Training</h2>

      {error ? <ErrorBanner message={error} /> : null}

      {models && models.length > 0 ? (
        <>
          <div className="mb-4 flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={selectAll}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50"
            >
              Chọn tất cả
            </button>
            <button
              type="button"
              onClick={clearAll}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50"
            >
              Bỏ chọn
            </button>
            <span className="text-sm text-slate-500">
              Đã chọn <strong>{selected.size}</strong> / {models.length} model
            </span>
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
            {models.map((model) => {
              const checked = selected.has(model.name);
              const runState = runStateOf(model.name);
              return (
                <label
                  key={model.name}
                  className={`flex items-start gap-3 rounded-xl border p-4 transition ${runState === "running"
                    ? "border-sky-400 bg-sky-50 motion-safe:animate-pulse"
                    : runState === "done"
                      ? "border-emerald-300 bg-emerald-50/60"
                      : checked
                        ? "border-emerald-400 bg-emerald-50"
                        : "border-slate-200 bg-white hover:border-slate-300"
                    } ${isTrainingActive ? "cursor-wait" : "cursor-pointer"}`}
                >
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => toggle(model.name)}
                    disabled={isTrainingActive}
                    aria-label={model.display_name}
                    className="mt-1 h-4 w-4 accent-emerald-600 disabled:cursor-wait"
                  />
                  <span>
                    <span className="flex items-center gap-2 font-medium text-slate-700">
                      {runState === "running" ? (
                        <span
                          className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-slate-300 border-t-sky-500"
                          data-testid={`training-spinner-${model.name}`}
                        />
                      ) : null}
                      {model.display_name}
                    </span>
                    {runState === "running" ? (
                      <span className="mt-1 inline-block rounded bg-sky-100 px-1.5 py-0.5 text-[11px] font-medium text-sky-700">
                        đang training…
                      </span>
                    ) : runState === "done" ? (
                      <span className="mt-1 inline-block rounded bg-emerald-100 px-1.5 py-0.5 text-[11px] font-medium text-emerald-700">
                        ✓ xong
                      </span>
                    ) : runState === "queued" ? (
                      <span className="mt-1 inline-block rounded bg-slate-100 px-1.5 py-0.5 text-[11px] text-slate-500">
                        đang chờ
                      </span>
                    ) : runState === "failed" ? (
                      <span className="mt-1 inline-block rounded bg-red-100 px-1.5 py-0.5 text-[11px] font-medium text-red-600">
                        thất bại
                      </span>
                    ) : null}
                    {/* <span className="mt-1 flex flex-wrap gap-1 text-[11px]">
                      {model.supports_sparse ? (
                        <span className="rounded bg-slate-100 px-1.5 py-0.5 text-slate-500">
                          sparse ✓
                        </span>
                      ) : null}
                      {model.supports_probability ? (
                        <span className="rounded bg-sky-100 px-1.5 py-0.5 text-sky-600">
                          probability
                        </span>
                      ) : (
                        <span className="rounded bg-amber-100 px-1.5 py-0.5 text-amber-600">
                          decision score
                        </span>
                      )}
                      {model.is_trained ? (
                        <span className="rounded bg-emerald-100 px-1.5 py-0.5 text-emerald-600">
                          đã train
                        </span>
                      ) : (
                        <span className="rounded bg-slate-100 px-1.5 py-0.5 text-slate-400">
                          chưa train
                        </span>
                      )}
                    </span> */}
                  </span>
                </label>
              );
            })}
          </div>

          <div className="mt-6">
            <button
              type="button"
              onClick={() => void handleStart()}
              disabled={isTrainingActive}
              className="rounded-lg bg-emerald-600 px-6 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {isTrainingActive ? "Đang training..." : "Bắt đầu training"}
            </button>
            {startError ? (
              <div className="mt-3">
                <ErrorBanner message={startError} />
              </div>
            ) : null}
          </div>
        </>
      ) : (
        <EmptyState title="Không tải được danh sách model" message="Kiểm tra backend" />
      )}

      {status ? (
        <div className="mt-6 rounded-xl border border-slate-200 bg-white p-6">
          <div className="flex items-center justify-between gap-3">
            {isTrainingActive ? (
              <Spinner
                label={`Đang training ${status.completed_models + 1} / ${status.total_models}${status.current_model
                  ? ` — ${displayNameOf(status.current_model)}…`
                  : "…"
                  }`}
              />
            ) : (
              <h3 className="font-semibold text-slate-700">
                {STATUS_LABEL[status.status] ?? status.status}
              </h3>
            )}
            <span className="shrink-0 text-sm text-slate-500">
              {status.completed_models} / {status.total_models} model
            </span>
          </div>
          <div className="mt-3">
            <ProgressBar
              percent={status.progress}
              color={
                status.status === "failed"
                  ? "bg-red-500"
                  : status.status === "completed"
                    ? "bg-emerald-500"
                    : "bg-sky-500"
              }
            />
          </div>
          <p className="mt-2 text-sm text-slate-500">
            Tiến độ: <strong>{status.progress.toFixed(0)}%</strong>
            {status.current_model && isTrainingActive ? (
              <>
                {" "}
                · Đang xử lý: <strong>{displayNameOf(status.current_model)}</strong>
              </>
            ) : null}
          </p>
          {status.status === "failed" && status.error ? (
            <div className="mt-3">
              <ErrorBanner message={status.error} />
            </div>
          ) : null}
          {status.status === "completed" ? (
            <div className="mt-3 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2">
              <p className="text-sm font-medium text-emerald-700">
                ✓ Tất cả {status.total_models}/{status.total_models} model đã được
                training.
              </p>
              <p className="mt-0.5 text-sm text-emerald-600">
                Xem kết quả so sánh tại trang Evaluation.
              </p>
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}