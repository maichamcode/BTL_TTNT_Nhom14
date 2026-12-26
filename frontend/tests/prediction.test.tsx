import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { ModelInfo } from "../src/types";

vi.mock("../src/api/client", () => ({
  fetchTrainingModels: vi.fn(),
  predictEmail: vi.fn(),
  errorMessage: (error: unknown) =>
    error instanceof Error ? error.message : "Lỗi không xác định",
}));

import { fetchTrainingModels, predictEmail } from "../src/api/client";
import { PredictionPage } from "../src/pages/PredictionPage";

const trainedModel: ModelInfo = {
  name: "knn",
  display_name: "K-Nearest Neighbors",
  supports_probability: true,
  supports_sparse: true,
  score_method: "predict_proba",
  config: {},
  is_trained: true,
};

describe("PredictionPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (fetchTrainingModels as ReturnType<typeof vi.fn>).mockResolvedValue([trainedModel]);
  });

  it("dự đoán email và hiển thị kết quả SPAM + score", async () => {
    (predictEmail as ReturnType<typeof vi.fn>).mockResolvedValue({
      predictions: [
        {
          model_name: "knn",
          display_name: "K-Nearest Neighbors",
          prediction: "spam",
          score: 0.93,
          score_type: "probability",
        },
      ],
      consensus: { spam: 1, ham: 0 },
      total_models: 1,
    });

    const user = userEvent.setup();
    render(<PredictionPage />);

    await waitFor(() =>
      expect(screen.getByLabelText(/chọn model/i)).toBeInTheDocument()
    );

    const textarea = screen.getByLabelText("Nội dung email");
    await user.type(textarea, "Congratulations! You have won a free prize now");

    await user.click(screen.getByRole("button", { name: "Dự đoán" }));

    await waitFor(() =>
      expect(screen.getByText(/1\/1 model → SPAM/i)).toBeInTheDocument()
    );
    expect(screen.getByText("93.00%")).toBeInTheDocument();
    expect(screen.getAllByText("K-Nearest Neighbors").length).toBeGreaterThan(0);
  });

  it("báo lỗi khi email rỗng", async () => {
    const user = userEvent.setup();
    render(<PredictionPage />);

    await waitFor(() =>
      expect(screen.getByLabelText(/chọn model/i)).toBeInTheDocument()
    );

    await user.click(screen.getByRole("button", { name: "Dự đoán" }));

    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(/nhập nội dung email/i)
    );
    expect(predictEmail).not.toHaveBeenCalled();
  });
});