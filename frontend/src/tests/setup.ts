import '@testing-library/jest-dom/vitest';

// Polyfill gọn nhẹ ResizeObserver cho Recharts ResponsiveContainer trong jsdom
if (typeof globalThis.ResizeObserver === 'undefined') {
  class ResizeObserverStub {
    observe() {}
    unobserve() {}
    disconnect() {}
  }
  globalThis.ResizeObserver = ResizeObserverStub;
}
