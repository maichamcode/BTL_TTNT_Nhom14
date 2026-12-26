import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { DatasetSummary } from "../src/types";

vi.mock("../src/api/client", () => ({
  fetchDatasetSummary: vi.fn(),
  uploadDataset: vi.fn(),
  errorMessage: (error: unknown) =>
    error instanceof Error ? error.message : "Lỗi không xác định",
}));

import { fetchDatasetSummary, uploadDataset } from "../src/api/client";
import { DatasetPage } from "../src/pages/DatasetPage";

const mockSummary: DatasetSummary = {
  filename: "emails.csv",
  text_column: "text",
  label_column: "label",
  total_rows: 30,
  spam_count: 15,
  ham_count: 14,
  columns: ["text", "label"],
  preview: [{ text: "win free money now", label: "spam" }],
  processed_at: "2026-01-01T00:00:00+00:00",
};

describe("DatasetPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (fetchDatasetSummary as ReturnType<typeof vi.fn>).mockResolvedValue(mockSummary);
  });

  it("hiển thị dataset summary sau khi có dataset", async () => {
    render(<DatasetPage />);
    await waitFor(() => {
      expect(screen.getAllByText("30").length).toBeGreaterThan(0);
      expect(screen.getAllByText("15").length).toBeGreaterThan(0);
      expect(screen.getAllByText("14").length).toBeGreaterThan(0);
    });
    expect(screen.getByText("Spam")).toBeInTheDocument();
    expect(screen.getByText("Ham")).toBeInTheDocument();
    expect(screen.getByText("win free money now")).toBeInTheDocument();
  });

  it("upload CSV gọi uploadDataset với file đã chọn", async () => {
    (uploadDataset as ReturnType<typeof vi.fn>).mockResolvedValue(mockSummary);
    render(<DatasetPage />);

    const input = screen.getByLabelText("Chọn file CSV") as HTMLInputElement;
    const file = new File(["a,b\n1,2"], "emails.csv", { type: "text/csv" });
    fireEvent.change(input, { target: { files: [file] } });

    await waitFor(() => expect(uploadDataset).toHaveBeenCalledTimes(1));
    expect(uploadDataset).toHaveBeenCalledWith(
      file,
      undefined,
      undefined,
      undefined,
      true
    );
  });

  it("tắt checkbox thì không gộp Subject", async () => {
    (uploadDataset as ReturnType<typeof vi.fn>).mockResolvedValue(mockSummary);
    render(<DatasetPage />);

    fireEvent.click(screen.getByLabelText(/Gộp cột/));
    const input = screen.getByLabelText("Chọn file CSV") as HTMLInputElement;
    const file = new File(["a,b\n1,2"], "emails.csv", { type: "text/csv" });
    fireEvent.change(input, { target: { files: [file] } });

    await waitFor(() => expect(uploadDataset).toHaveBeenCalledTimes(1));
    expect(uploadDataset).toHaveBeenCalledWith(
      file,
      undefined,
      undefined,
      undefined,
      false
    );
  });

  it("từ chối file không phải CSV", async () => {
    render(<DatasetPage />);

    const input = screen.getByLabelText("Chọn file CSV") as HTMLInputElement;
    const file = new File(["hello"], "notes.txt", { type: "text/plain" });
    fireEvent.change(input, { target: { files: [file] } });

    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent("Chỉ chấp nhận file CSV")
    );
    expect(uploadDataset).not.toHaveBeenCalled();
  });
});