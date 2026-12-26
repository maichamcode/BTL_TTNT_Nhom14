import { useState } from "react";

import { Layout, type PageId } from "./components/Layout";
import { useHealth } from "./hooks/useHealth";
import { DashboardPage } from "./pages/DashboardPage";
import { DatasetPage } from "./pages/DatasetPage";
import { EvaluationPage } from "./pages/EvaluationPage";
import { PredictionPage } from "./pages/PredictionPage";
import { TrainingPage } from "./pages/TrainingPage";

export default function App() {
  const [page, setPage] = useState<PageId>("dashboard");
  const { online } = useHealth();

  return (
    <Layout page={page} onNavigate={setPage} online={online}>
      {page === "dashboard" ? <DashboardPage onNavigate={setPage} /> : null}
      {page === "dataset" ? <DatasetPage /> : null}
      {page === "training" ? <TrainingPage /> : null}
      {page === "evaluation" ? <EvaluationPage /> : null}
      {page === "prediction" ? <PredictionPage /> : null}
    </Layout>
  );
}