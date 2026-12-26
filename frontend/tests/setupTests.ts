import "@testing-library/jest-dom";

// jsdom chưa có ResizeObserver — Recharts cần nó
class ResizeObserverMock {
  observe(): void {}
  unobserve(): void {}
  disconnect(): void {}
}

if (typeof window !== "undefined") {
  (window as unknown as { ResizeObserver?: unknown }).ResizeObserver =
    window.ResizeObserver ?? ResizeObserverMock;

  Object.defineProperty(window, "matchMedia", {
    writable: true,
    value: (query: string) => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: () => {},
      removeListener: () => {},
      addEventListener: () => {},
      removeEventListener: () => {},
      dispatchEvent: () => false,
    }),
  });
}