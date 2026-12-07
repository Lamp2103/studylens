import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
import { ApiError } from '../api';
import { AuthProvider } from '../context';
import {
  mockCurrentUser,
  mockDashboardSummary,
  mockRecommendations,
  mockTopicList,
} from '../mocks';
import { DashboardPage } from '../pages/DashboardPage';
import { WeeklyProgressPage } from '../pages/WeeklyProgressPage';
import { AppRoutes } from '../routes';
import type { TopicStat } from '../types';

function renderWithProviders(ui: React.ReactElement, initialEntries = ['/']) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={initialEntries}>
        <AuthProvider initialUser={mockCurrentUser}>{ui}</AuthProvider>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('Kiểm thử tổng hợp trạng thái UI & NFR04/NFR11 (W4-A5)', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('DashboardPage hiển thị trạng thái loading, sau đó báo lỗi và cho phép Thử lại thành công', async () => {
    const summarySpy = vi
      .spyOn(api, 'getDashboardSummary')
      .mockRejectedValueOnce(new ApiError(500, 'internal_error', 'Máy chủ tạm thời gián đoạn.'))
      .mockResolvedValueOnce(mockDashboardSummary);
    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendations);

    renderWithProviders(<DashboardPage />);

    // Đang tải ban đầu (LoadingSkeleton)
    expect(screen.getAllByRole('status', { name: 'Đang tải dữ liệu...' }).length).toBeGreaterThan(
      0,
    );

    // Lỗi hiển thị kèm nút Thử lại
    expect(await screen.findByRole('alert')).toHaveTextContent('Máy chủ tạm thời gián đoạn.');
    fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }));

    // Sau khi thử lại thành công, dữ liệu KPI xuất hiện
    const kpiSection = await screen.findByLabelText('Các chỉ số học tập chính');
    expect(within(kpiSection).getByText('65%')).toBeInTheDocument();
    expect(summarySpy).toHaveBeenCalledTimes(2);
  });

  it('DashboardPage phân biệt tuyệt đối chủ đề điểm 0% thật với chủ đề chưa có dữ liệu (null)', async () => {
    const zeroTopic: TopicStat = {
      ...mockTopicList.items[0],
      id: 101,
      name: 'Chủ đề điểm không thật',
      avg_pct: 0,
      label: 'weak',
      assessments_done: 2,
      assessments_assigned: 2,
    };
    const noDataTopic: TopicStat = {
      ...mockTopicList.items[1],
      id: 102,
      name: 'Chủ đề chưa làm bài nào',
      avg_pct: null,
      label: 'no_data',
      assessments_done: 0,
      assessments_assigned: 2,
      wrong_rate_pct: null,
    };

    vi.spyOn(api, 'getDashboardSummary').mockResolvedValue(mockDashboardSummary);
    vi.spyOn(api, 'getTopics').mockResolvedValue({
      as_of: mockTopicList.as_of,
      items: [zeroTopic, noDataTopic],
    });
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendations);

    renderWithProviders(<DashboardPage />);

    const topicList = await screen.findByLabelText('Danh sách điểm và nhãn theo chủ đề');
    const zeroItem = within(topicList).getByText('Chủ đề điểm không thật').closest('a')!;
    const noDataItem = within(topicList).getByText('Chủ đề chưa làm bài nào').closest('a')!;

    expect(within(zeroItem).getByText('0%')).toBeInTheDocument();
    expect(within(zeroItem).getByText('Yếu')).toBeInTheDocument();

    expect(within(noDataItem).getByText('Chưa có dữ liệu')).toBeInTheDocument();
    expect(within(noDataItem).queryByText('0%')).not.toBeInTheDocument();
  });

  it('WeeklyProgressPage hiển thị trạng thái rỗng khi môn học chưa có tuần nào', async () => {
    vi.spyOn(api, 'getWeeklyProgress').mockResolvedValue({
      as_of: '2026-11-12T11:00:00.000Z',
      current_week: 0,
      total_weeks: 6,
      trend: { status: 'insufficient', delta_pct: null, latest_week: null, previous_week: null },
      weeks: [],
    });

    renderWithProviders(<WeeklyProgressPage />);

    expect(await screen.findByText('Chưa có dữ liệu theo tuần')).toBeInTheDocument();
  });

  it('AppLayout cung cấp skip link cho điều hướng bàn phím (NFR11)', async () => {
    vi.spyOn(api, 'getDashboardSummary').mockResolvedValue(mockDashboardSummary);
    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendations);

    renderWithProviders(<AppRoutes />, ['/']);

    const skipLink = screen.getByRole('link', { name: 'Chuyển tới nội dung chính' });
    expect(skipLink).toHaveAttribute('href', '#main-content');
    expect(screen.getByRole('main')).toHaveAttribute('id', 'main-content');
  });

  it('hiển thị nhãn Dữ liệu thử nghiệm nhất quán ở đầu trang Tiến bộ theo tuần khi user.is_synthetic = true (NFR07)', async () => {
    vi.spyOn(api, 'getWeeklyProgress').mockResolvedValue({
      as_of: '2026-11-12T11:00:00.000Z',
      current_week: 5,
      total_weeks: 6,
      trend: { status: 'insufficient', delta_pct: null, latest_week: null, previous_week: null },
      weeks: [],
    });

    renderWithProviders(<WeeklyProgressPage />);

    expect(await screen.findByText('Dữ liệu thử nghiệm')).toBeInTheDocument();
  });
});
