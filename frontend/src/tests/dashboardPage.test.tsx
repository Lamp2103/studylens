import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
import { mockDashboardSummary, mockRecommendations, mockTopicList } from '../mocks';
import { DashboardPage } from '../pages/DashboardPage';

function renderDashboard() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('DashboardPage (W3-A3)', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('hiển thị đủ 4 thẻ KPI, nhãn Dữ liệu thử nghiệm (is_synthetic=true), biểu đồ chủ đề và gợi ý #1', async () => {
    vi.spyOn(api, 'getDashboardSummary').mockResolvedValue(mockDashboardSummary);
    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendations);

    renderDashboard();

    const kpiSection = await screen.findByLabelText('Các chỉ số học tập chính');
    expect(within(kpiSection).getByText('65%')).toBeInTheDocument();
    expect(within(kpiSection).getByText('15 / 17 bài')).toBeInTheDocument();
    expect(within(kpiSection).getByText('Giảm')).toBeInTheDocument();
    expect(within(kpiSection).getByText('Thời gian học')).toBeInTheDocument();

    // Nhãn "Dữ liệu thử nghiệm" xuất hiện khi is_synthetic = true (NFR07)
    expect(screen.getAllByText('Dữ liệu thử nghiệm').length).toBeGreaterThanOrEqual(1);

    // Chủ đề & nhãn NFR11 + gợi ý ưu tiên #1 có giải thích (FR05, FR06)
    expect(
      screen.getByRole('heading', { level: 2, name: 'Điểm trung bình theo chủ đề' }),
    ).toBeInTheDocument();
    expect(screen.getByText(mockRecommendations.items[0].reason_text)).toBeInTheDocument();
  });

  it('ẩn nhãn Dữ liệu thử nghiệm khi is_synthetic = false và hiển thị Chưa có dữ liệu khi average_pct = null', async () => {
    vi.spyOn(api, 'getDashboardSummary').mockResolvedValue({
      ...mockDashboardSummary,
      is_synthetic: false,
      average_pct: null,
      trend: { status: 'insufficient', delta_pct: null, latest_week: null, previous_week: null },
    });
    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getRecommendations').mockResolvedValue({
      as_of: mockRecommendations.as_of,
      items: [],
      empty_reason: 'insufficient_data',
    });

    renderDashboard();

    expect(await screen.findByText('Điểm trung bình')).toBeInTheDocument();
    expect(screen.getByText('Chưa có dữ liệu')).toBeInTheDocument();
    expect(screen.queryByText('Dữ liệu thử nghiệm')).not.toBeInTheDocument();
    expect(screen.getByText('Chưa đủ dữ liệu để gợi ý. Hãy làm thêm bài tập.')).toBeInTheDocument();
  });
});
