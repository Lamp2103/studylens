import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
import { clearAccessToken, setAccessToken } from '../api';
import { mockRecommendations, mockRecommendationsEmpty } from '../mocks';
import { RecommendationPage } from '../pages/RecommendationPage';

function renderRecommendations() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <RecommendationPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('RecommendationPage nối API thật (W4-A1)', () => {
  const originalFetch = globalThis.fetch;

  afterEach(() => {
    globalThis.fetch = originalFetch;
    clearAccessToken();
    vi.restoreAllMocks();
  });

  it('gọi GET /recommendations kèm Bearer JWT, sắp theo rank, hiển thị từng dòng reasons và metrics (FR05, FR06, NFR05)', async () => {
    setAccessToken('jwt-real-token');
    const unordered = {
      ...mockRecommendations,
      items: [...mockRecommendations.items].reverse(),
    };
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(unordered), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    );
    globalThis.fetch = fetchMock;

    renderRecommendations();

    const headings = await screen.findAllByRole('heading', { level: 2 });
    expect(headings.map((h) => h.textContent)).toEqual([
      'Đồ thị',
      'Cây nhị phân',
      'Sắp xếp và tìm kiếm',
    ]);

    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe('http://127.0.0.1:8000/recommendations');
    expect((init.headers as Record<string, string>).Authorization).toBe('Bearer jwt-real-token');

    expect(screen.getByText('Điểm ưu tiên: 66,7 / 100')).toBeInTheDocument();
    for (const reason of mockRecommendations.items[0].reasons) {
      expect(screen.getByText(reason.detail)).toBeInTheDocument();
    }
    expect(screen.getAllByText(/15\/20 câu/).length).toBeGreaterThanOrEqual(2);
    expect(screen.getByText(/Bài gần nhất 20% so với bài trước 30%/)).toBeInTheDocument();
  });

  it('hiển thị AlertBanner khi mất kết nối backend thay vì âm thầm hiển thị mock (NFR08)', async () => {
    globalThis.fetch = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'));

    renderRecommendations();

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Không thể kết nối tới máy chủ StudyLens',
    );
    expect(screen.getByRole('button', { name: 'Thử lại' })).toBeInTheDocument();
  });

  it('hiển thị đúng trạng thái rỗng cho empty_reason = no_topic_needs_review', async () => {
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendationsEmpty);

    renderRecommendations();

    expect(
      await screen.findByText('Hiện chưa có chủ đề nào cần ôn gấp. Hãy tiếp tục duy trì!'),
    ).toBeInTheDocument();
  });

  it('hiển thị đúng trạng thái rỗng cho empty_reason = insufficient_data kèm nút xem chủ đề', async () => {
    vi.spyOn(api, 'getRecommendations').mockResolvedValue({
      as_of: mockRecommendationsEmpty.as_of,
      items: [],
      empty_reason: 'insufficient_data',
    });

    renderRecommendations();

    expect(
      await screen.findByText('Chưa đủ dữ liệu để gợi ý. Hãy làm thêm bài tập.'),
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Xem danh sách chủ đề/ })).toHaveAttribute(
      'href',
      '/topics',
    );
  });
});
