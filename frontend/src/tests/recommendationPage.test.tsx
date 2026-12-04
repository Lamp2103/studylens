import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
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

describe('RecommendationPage (W3-A6)', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('hiển thị danh sách thẻ gợi ý, từng dòng lý do (reasons) và số liệu bằng chứng (FR05, FR06, NFR05)', async () => {
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendations);

    renderRecommendations();

    expect(await screen.findByText('Ưu tiên #1')).toBeInTheDocument();
    expect(screen.getByText('Ưu tiên #2')).toBeInTheDocument();
    expect(screen.getByText('Ưu tiên #3')).toBeInTheDocument();

    expect(screen.getByRole('heading', { level: 2, name: 'Đồ thị' })).toBeInTheDocument();
    expect(screen.getByText('Điểm ưu tiên: 66,7 / 100')).toBeInTheDocument();

    // Kiểm tra hiển thị từng dòng reasons[].detail của gợi ý #1
    for (const reason of mockRecommendations.items[0].reasons) {
      expect(screen.getByText(reason.detail)).toBeInTheDocument();
    }

    // Kiểm tra nhãn lý do và số liệu bằng chứng
    expect(screen.getAllByText('Điểm trung bình thấp').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Tỷ lệ câu sai cao').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Xu hướng giảm').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/15\/20 câu/).length).toBeGreaterThanOrEqual(2);
  });

  it('hiển thị đúng trạng thái rỗng cho empty_reason = no_topic_needs_review', async () => {
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendationsEmpty);

    renderRecommendations();

    expect(
      await screen.findByText('Hiện chưa có chủ đề nào cần ôn gấp. Hãy tiếp tục duy trì!'),
    ).toBeInTheDocument();
  });

  it('hiển thị đúng trạng thái rỗng cho empty_reason = insufficient_data', async () => {
    vi.spyOn(api, 'getRecommendations').mockResolvedValue({
      as_of: mockRecommendationsEmpty.as_of,
      items: [],
      empty_reason: 'insufficient_data',
    });

    renderRecommendations();

    expect(
      await screen.findByText('Chưa đủ dữ liệu để gợi ý. Hãy làm thêm bài tập.'),
    ).toBeInTheDocument();
  });
});
