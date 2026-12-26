import {
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { EvaluationResults } from "../src/types";

vi.mock("../src/api/client", () => ({
  fetchEvaluationResults: vi.fn(),
  errorMessage: (error: unknown) =>
    error instanceof Error ? error.message : "Lỗi không xác định",
}));

import { fetchEvaluationResults } from "../src/api/client";
import { EvaluationPage } from "../src/pages/EvaluationPage";

const results: EvaluationResults = {
  models: [
    {
      model_name: "knn",
      display_name: "K-Nearest Neighbors",
      accuracy: 0.95,
      precision: 0.93,
      recall: 0.97,
      f1: 0.95,
      roc_auc: 0.98,
      training_time: 1.234,
      prediction_time: 0.012,
      prediction_time_per_sample_ms: 0.6,
      tn: 10,
      fp: 1,
      fn: 2,
      tp: 8,
      n_train_samples: 100,
      n_test_samples: 21,
      supports_roc_auc: true,
      trained_at: "2026-01-01T00:00:00+00:00",
    },
    {
      model_name: "linear_svm",
      display_name: "Linear SVM",
      accuracy: 0.9,
      precision: 0.88,
      recall: 0.92,
      f1: 0.9,
      roc_auc: 0.97,
      training_time: 0.5,
      prediction_time: 0.01,
      prediction_time_per_sample_ms: 0.5,
      tn: 9,
      fp: 2,
      fn: 3,
      tp: 7,
      n_train_samples: 100,
      n_test_samples: 21,
      supports_roc_auc: true,
      trained_at: "2026-01-01T00:00:00+00:00",
    },
  ],
  best_model: {
    model_name: "knn",
    display_name: "K-Nearest Neighbors",
    f1: 0.95,
    roc_auc: 0.98,
  },
  total_training_time: 1.734,
};

describe("EvaluationPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (fetchEvaluationResults as ReturnType<typeof vi.fn>).mockResolvedValue(results);
  });

  it("hiển thị bảng metrics với đầy đủ model", async () => {
    render(<EvaluationPage />);

    const table = await screen.findByTestId("metrics-table");
    expect(within(table).getByText("K-Nearest Neighbors")).toBeInTheDocument();
    expect(within(table).getByText("Linear SVM")).toBeInTheDocument();
  });

  it("hiển thị best model và giá trị F1", async () => {
    render(<EvaluationPage />);

    await waitFor(() =>
      expect(screen.getByTestId("best-model-card")).toBeInTheDocument()
    );
    expect(
      within(screen.getByTestId("best-model-card")).getByText(
        "K-Nearest Neighbors"
      )
    ).toBeInTheDocument();
    // F1 = 0.95 -> "95.00%" (ít nhất một ô trong bảng)
    expect(screen.getAllByText("95.00%").length).toBeGreaterThan(0);
  });

  it("lọc model theo tên", async () => {
    render(<EvaluationPage />);

    const table = await screen.findByTestId("metrics-table");
    const input = screen.getByLabelText("Lọc model");
    fireEvent.change(input, { target: { value: "SVM" } });

    await waitFor(() => {
      expect(within(table).queryByText("K-Nearest Neighbors")).not.toBeInTheDocument();
      expect(within(table).getByText("Linear SVM")).toBeInTheDocument();
    });
  });
});