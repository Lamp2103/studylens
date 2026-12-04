import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
import { mockWeeklyProgress } from '../mocks';
import { WeeklyProgressPage } from '../pages/WeeklyProgressPage';

function renderWeeklyProgress() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <WeeklyProgressPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('WeeklyProgressPage (W3-A5)', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('hiển thị tóm tắt xu hướng, biểu đồ đường và bảng 6 tuần với tuần tương lai là Chưa có dữ liệu', async () => {
    vi.spyOn(api, 'getWeeklyProgress').mockResolvedValue(mockWeeklyProgress);

    renderWeeklyProgress();

    const summary = await screen.findByLabelText('Tóm tắt xu hướng theo tuần');
    expect(within(summary).getByText('35%')).toBeInTheDocument();
    expect(within(summary).getByText('50%')).toBeInTheDocument();
    expect(within(summary).getByText('Giảm')).toBeInTheDocument();

    expect(
      screen.getByRole('heading', { level: 2, name: 'Biểu đồ điểm trung bình theo tuần' }),
    ).toBeInTheDocument();

    const table = screen.getByRole('table');
    const week6Row = within(table).getByText('Tuần 6').closest('tr')!;
    expect(within(week6Row).getByText('Sắp tới')).toBeInTheDocument();
    expect(within(week6Row).getByText('Chưa giao')).toBeInTheDocument();
    expect(within(week6Row).getByText('Chưa có dữ liệu')).toBeInTheDocument();
    expect(within(week6Row).queryByText('0%')).not.toBeInTheDocument();
  });

  it('phân biệt rõ điểm 0% thật với tuần chưa có dữ liệu (null)', async () => {
    vi.spyOn(api, 'getWeeklyProgress').mockResolvedValue({
      ...mockWeeklyProgress,
      weeks: [
        {
          week_no: 1,
          state: 'past',
          avg_pct: 0,
          assessments_done: 1,
          assessments_assigned: 1,
          by_topic: [{ topic_id: 1, name: 'Mảng và chuỗi', avg_pct: 0, done: 1 }],
        },
        {
          week_no: 2,
          state: 'future',
          avg_pct: null,
          assessments_done: 0,
          assessments_assigned: 0,
          by_topic: [],
        },
      ],
    });

    renderWeeklyProgress();

    const table = await screen.findByRole('table');
    const week1Row = within(table).getByText('Tuần 1').closest('tr')!;
    const week2Row = within(table).getByText('Tuần 2').closest('tr')!;

    expect(within(week1Row).getAllByText('0%').length).toBeGreaterThanOrEqual(1);
    expect(within(week2Row).getByText('Chưa có dữ liệu')).toBeInTheDocument();
    expect(within(week2Row).queryByText('0%')).not.toBeInTheDocument();
  });
});
