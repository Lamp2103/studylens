import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
import { mockTopicList, mockTopicResults } from '../mocks';
import { TopicDetailPage } from '../pages/TopicDetailPage';
import type { TopicResults } from '../types';

function renderTopicDetail(path = '/topics/4') {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/topics" element={<TopicDetailPage />} />
          <Route path="/topics/:topicId" element={<TopicDetailPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('TopicDetailPage (W3-A4)', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('hiển thị thống kê chủ đề, lịch sử nhiều lần làm và nhãn Chưa giao / Chưa làm', async () => {
    const sampleWithMultipleAttemptsAndNotAssigned: TopicResults = {
      ...mockTopicResults,
      assessments: [
        {
          ...mockTopicResults.assessments[0],
          latest: {
            id: 28,
            attempt_no: 2,
            score: 7.0,
            pct: 70.0,
            wrong_count: 3,
            started_at: '2026-11-02T05:00:00.000Z',
            completed_at: '2026-11-02T05:25:00.000Z',
            duration_seconds: 1500,
          },
          attempts: [
            mockTopicResults.assessments[0].attempts[0],
            {
              id: 28,
              attempt_no: 2,
              score: 7.0,
              pct: 70.0,
              wrong_count: 3,
              started_at: '2026-11-02T05:00:00.000Z',
              completed_at: '2026-11-02T05:25:00.000Z',
              duration_seconds: 1500,
            },
          ],
        },
        mockTopicResults.assessments[2], // not_done
        {
          assessment_id: 18,
          title: 'Cây nhị phân – Kiểm tra tuần 6',
          type: 'exam',
          week_no: 6,
          total_questions: 20,
          max_score: 20,
          due_date: '2026-11-22',
          status: 'not_assigned',
          latest: null,
          attempts: [],
        },
      ],
    };

    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getTopicResults').mockResolvedValue(sampleWithMultipleAttemptsAndNotAssigned);

    renderTopicDetail('/topics/4');

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Chi tiết chủ đề: Cây nhị phân' }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { level: 2, name: /Chủ đề 4: Cây nhị phân/ }),
    ).toBeInTheDocument();
    expect(screen.getByText('45%')).toBeInTheDocument();
    expect(screen.getByText('55%')).toBeInTheDocument();

    // Lịch sử nhiều lần làm bài
    expect(screen.getByText('Lần 1:')).toBeInTheDocument();
    expect(screen.getByText('Lần 2:')).toBeInTheDocument();
    expect(screen.getByText('● Lần gần nhất')).toBeInTheDocument();

    // Trạng thái Đã làm / Chưa làm / Chưa giao (metrics-definition.md mục 8)
    expect(screen.getByText('Đã làm')).toBeInTheDocument();
    expect(screen.getByText('Chưa làm')).toBeInTheDocument();
    expect(screen.getAllByText('Chưa giao').length).toBeGreaterThanOrEqual(1);
  });

  it('hiển thị AlertBanner khi chủ đề không tồn tại (404)', async () => {
    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getTopicResults').mockRejectedValue(
      new api.ApiError(404, 'not_found', 'Không tìm thấy chủ đề #999.'),
    );

    renderTopicDetail('/topics/999');

    expect(await screen.findByRole('alert')).toHaveTextContent('Không tìm thấy chủ đề #999.');
  });
});
