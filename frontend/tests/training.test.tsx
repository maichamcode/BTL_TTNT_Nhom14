import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { ModelInfo } from "../src/types";

vi.mock("../src/api/client", () => ({
  fetchTrainingModels: vi.fn(),
  startTraining: vi.fn(),
  fetchTrainingStatus: vi.fn(),
  errorMessage: (error: unknown) =>
    error instanceof Error ? error.message : "Lỗi không xác định",
}));

import {
  fetchTrainingModels,
  fetchTrainingStatus,
  startTraining,
} from "../src/api/client";
import { TrainingPage } from "../src/pages/TrainingPage";

const MODEL_NAMES = [
  "multinomial_nb",
  "complement_nb",
  "logistic_regression",
  "sgd",
  "linear_svm",
  "decision_tree",
  "random_forest",
  "extra_trees",
  "gradient_boosting",
  "knn",
];

const models: ModelInfo[] = MODEL_NAMES.map((name, index) => ({
  name,
  display_name: `Model ${index}`,
  supports_probability: true,
  supports_sparse: true,
  score_method: "predict_proba",
  config: {},
  is_trained: false,
}));

describe("TrainingPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (fetchTrainingModels as ReturnType<typeof vi.fn>).mockResolvedValue(models);
  });

  it("hiển thị 10 model cards", async () => {
    render(<TrainingPage />);
    await waitFor(() =>
      expect(
        screen.getByText(
          (_, element) => element?.textContent === "Đã chọn 0 / 10 model"
        )
      ).toBeInTheDocument()
    );
    expect(screen.getByText("Model 0")).toBeInTheDocument();
    expect(screen.getByText("Model 9")).toBeInTheDocument();
  });

  it("hiển thị trạng thái hoàn tất sau khi bắt đầu training", async () => {
    (startTraining as ReturnType<typeof vi.fn>).mockResolvedValue({
      run_id: "run123",
      status: "queued",
      total_models: 2,
    });
    (fetchTrainingStatus as ReturnType<typeof vi.fn>).mockResolvedValue({
      run_id: "run123",
      status: "completed",
      total_models: 2,
      completed_models: 2,
      current_model: "knn",
      progress: 100,
      started_at: null,
      finished_at: null,
      error: null,
    });

    const user = userEvent.setup();
    render(<TrainingPage />);

    const startButton = await screen.findByRole("button", {
      name: /bắt đầu training/i,
    });
    await user.click(screen.getByLabelText("Model 0"));
    await user.click(startButton);

    await waitFor(() => expect(screen.getByText("Hoàn tất")).toBeInTheDocument());
    expect(screen.getByText(/2 \/ 2 model/i)).toBeInTheDocument();
    expect(startTraining).toHaveBeenCalledWith(["multinomial_nb"]);
  });
});