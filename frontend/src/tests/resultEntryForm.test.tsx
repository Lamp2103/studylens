import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
import { ApiError, queryKeys } from '../api';
import { ResultEntryForm } from '../components/dashboard/ResultEntryForm';
import { mockErrors, mockResultCreated, mockTopicResults } from '../mocks';

function renderForm() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  const invalidateSpy = vi.spyOn(queryClient, 'invalidateQueries');

  const view = render(
    <QueryClientProvider client={queryClient}>
      <ResultEntryForm topicId={4} assessments={mockTopicResults.assessments} />
    </QueryClientProvider>,
  );

  return { ...view, queryClient, invalidateSpy };
}

describe('ResultEntryForm & useCreateResult (W4-A2, FR08, NFR08)', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('kiểm tra phía client: chặn gửi API khi điểm vượt max_score hoặc câu sai vượt total_questions', () => {
    const createSpy = vi.spyOn(api, 'createResult');
    renderForm();

    fireEvent.change(screen.getByLabelText(/Điểm đạt được/), { target: { value: '12' } });
    fireEvent.change(screen.getByLabelText(/Số câu trả lời sai/), { target: { value: '15' } });
    fireEvent.click(screen.getByRole('button', { name: /Lưu kết quả/ }));

    expect(createSpy).not.toHaveBeenCalled();
    expect(screen.getByText(/Điểm số không được vượt quá thang điểm tối đa/)).toBeInTheDocument();
    expect(screen.getByText(/Số câu sai không được vượt quá tổng số câu/)).toBeInTheDocument();
  });

  it('gửi POST /results hợp lệ, hiển thị phản hồi và làm mới toàn bộ cache TanStack Query', async () => {
    const createSpy = vi.spyOn(api, 'createResult').mockResolvedValue(mockResultCreated);
    const { invalidateSpy } = renderForm();

    fireEvent.change(screen.getByLabelText(/Điểm đạt được/), { target: { value: '8' } });
    fireEvent.change(screen.getByLabelText(/Số câu trả lời sai/), { target: { value: '2' } });
    fireEvent.change(screen.getByLabelText(/Thời gian làm bài/), { target: { value: '20' } });
    fireEvent.click(screen.getByRole('button', { name: /Lưu kết quả/ }));

    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledWith({
        assessment_id: mockTopicResults.assessments[0].assessment_id,
        score: 8,
        wrong_count: 2,
        duration_seconds: 1200,
      });
    });

    expect(await screen.findByText(/Đã lưu lần làm thứ/)).toBeInTheDocument();

    const invalidatedKeys = invalidateSpy.mock.calls.map((call) => call[0]?.queryKey);
    expect(invalidatedKeys).toContainEqual(queryKeys.dashboardSummary);
    expect(invalidatedKeys).toContainEqual(queryKeys.topics);
    expect(invalidatedKeys).toContainEqual(queryKeys.topicResults(4));
    expect(invalidatedKeys).toContainEqual(queryKeys.strengthsWeaknesses);
    expect(invalidatedKeys).toContainEqual(queryKeys.weeklyProgress);
    expect(invalidatedKeys).toContainEqual(queryKeys.recommendations);
  });

  it('hiển thị lỗi 422 validation_error từ server theo từng trường', async () => {
    const err422 = mockErrors.validation.error;
    vi.spyOn(api, 'createResult').mockRejectedValue(
      new ApiError(422, err422.code, err422.message, err422.fields),
    );
    renderForm();

    fireEvent.change(screen.getByLabelText(/Điểm đạt được/), { target: { value: '7' } });
    fireEvent.change(screen.getByLabelText(/Số câu trả lời sai/), { target: { value: '3' } });
    fireEvent.click(screen.getByRole('button', { name: /Lưu kết quả/ }));

    expect(await screen.findByText(err422.message)).toBeInTheDocument();
    expect(screen.getByLabelText(/Điểm đạt được/)).toHaveAttribute('aria-invalid', 'true');
    if (err422.fields?.[0]) {
      expect(screen.getAllByText(err422.fields[0].message).length).toBeGreaterThanOrEqual(1);
    }
  });

  it.each([
    [409, 'assessment_not_assigned' as const, 'Bài này chưa được giao nên chưa thể nộp kết quả.'],
    [404, 'not_found' as const, 'Không tìm thấy bài đánh giá yêu cầu.'],
  ])('hiển thị rõ lỗi HTTP %i (%s) từ server', async (status, code, message) => {
    vi.spyOn(api, 'createResult').mockRejectedValue(new ApiError(status, code, message));
    renderForm();

    fireEvent.change(screen.getByLabelText(/Điểm đạt được/), { target: { value: '7' } });
    fireEvent.change(screen.getByLabelText(/Số câu trả lời sai/), { target: { value: '3' } });
    fireEvent.click(screen.getByRole('button', { name: /Lưu kết quả/ }));

    expect(await screen.findByRole('alert')).toHaveTextContent(message);
  });

  it('giữ nguyên thông báo lưu thành công khi danh sách assessments được refetch trong cùng chủ đề', async () => {
    vi.spyOn(api, 'createResult').mockResolvedValue(mockResultCreated);
    const { rerender, queryClient } = renderForm();

    fireEvent.change(screen.getByLabelText(/Điểm đạt được/), { target: { value: '8' } });
    fireEvent.change(screen.getByLabelText(/Số câu trả lời sai/), { target: { value: '2' } });
    fireEvent.click(screen.getByRole('button', { name: /Lưu kết quả/ }));

    expect(await screen.findByText(/Đã lưu lần làm thứ/)).toBeInTheDocument();

    // Mô phỏng TanStack Query refetch trả về mảng assessments mới trong cùng topicId = 4
    rerender(
      <QueryClientProvider client={queryClient}>
        <ResultEntryForm topicId={4} assessments={[...mockTopicResults.assessments]} />
      </QueryClientProvider>,
    );

    expect(screen.getByText(/Đã lưu lần làm thứ/)).toBeInTheDocument();
  });
});
