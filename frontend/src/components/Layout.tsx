import type { ReactNode } from "react";

export type PageId =
  | "dashboard"
  | "dataset"
  | "training"
  | "evaluation"
  | "prediction";

const NAV_ITEMS: { id: PageId; label: string; icon: string }[] = [
  { id: "dashboard", label: "Dashboard", icon: "📊" },
  { id: "dataset", label: "Dataset", icon: "📁" },
  { id: "training", label: "Training", icon: "🤖" },
  { id: "evaluation", label: "Evaluation", icon: "📈" },
  { id: "prediction", label: "Prediction", icon: "✉️" },
];

type LayoutProps = {
  page: PageId;
  onNavigate: (page: PageId) => void;
  online: boolean;
  children: ReactNode;
};

export function Layout({ page, onNavigate, online, children }: LayoutProps) {
  return (
    <div className="min-h-screen bg-slate-100">
      <header className="bg-slate-900 text-white shadow-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
          <div className="flex items-center gap-2">
            <span className="text-2xl">📧</span>
            <div>
              <h1 className="text-lg font-bold leading-tight">
                Email Spam Classifier
              </h1>
              <p className="text-xs text-slate-400">
                So sánh 10 thuật toán Machine Learning
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 rounded-full bg-slate-800 px-3 py-1 text-sm">
            <span
              className={`h-2.5 w-2.5 rounded-full ${online ? "bg-emerald-400" : "bg-red-500"
                }`}
              data-testid="health-dot"
            />
            <span className="text-slate-300">
              {online ? "Backend online" : "Backend offline"}
            </span>
          </div>
        </div>
        <nav className="mx-auto flex max-w-7xl gap-1 overflow-x-auto px-4">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onNavigate(item.id)}
              className={`whitespace-nowrap border-b-2 px-4 py-2 text-sm font-medium transition-colors ${page === item.id
                ? "border-emerald-400 text-white"
                : "border-transparent text-slate-400 hover:text-white"
                }`}
            >
              <span className="mr-1">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-6">{children}</main>
      {/* <footer className="mx-auto max-w-7xl px-4 pb-6 text-xs text-slate-400">
        Nhóm 14
      </footer> */}
    </div>
  );
}