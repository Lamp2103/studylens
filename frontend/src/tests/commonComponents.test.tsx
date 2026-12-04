import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { ApiError } from '../api';
import {
  AlertBanner,
  DataSourceTag,
  EmptyState,
  QueryStateBoundary,
  StatusBadge,
  TrendBadge,
} from '../components/common';
import type { Label, TrendStatus } from '../types';
import { formatDeltaPct, formatPercent, formatStudyMinutes } from '../utils';

describe('Định dạng số và ánh xạ chữ (metrics-definition.md mục 8 & NFR04)', () => {
  it('phân biệt tuyệt đối null và điểm 0', () => {
    expect(formatPercent(null)).toBe('Chưa có dữ liệu');
    expect(formatPercent(0)).toBe('0%');
    expect(formatPercent(75.0)).toBe('75%');
    expect(formatPercent(78.3)).toBe('78,3%');
  });

  it('định dạng đúng chênh lệch điểm % và thời gian học', () => {
    expect(formatDeltaPct(null)).toBe('—');
    expect(formatDeltaPct(9.5)).toBe('+9,5 điểm %');
    expect(formatDeltaPct(-15.0)).toBe('−15 điểm %');
    expect(formatStudyMinutes(750)).toBe('12 giờ 30 phút');
    expect(formatStudyMinutes(45)).toBe('45 phút');
  });
});

describe('Thành phần nhãn & khả năng tiếp cận (NFR11, NFR07)', () => {
  it.each<[Label, string, string]>([
    ['strong', '✓', 'Mạnh'],
    ['medium', '~', 'Trung bình'],
    ['weak', '!', 'Yếu'],
    ['insufficient', '◌', 'Chưa đủ dữ liệu'],
    ['no_data', '—', 'Chưa có dữ liệu'],
  ])('StatusBadge hiển thị cả biểu tượng lẫn chữ cho %s', (label, symbol, text) => {
    render(<StatusBadge label={label} />);
    expect(screen.getByText(symbol)).toBeInTheDocument();
    expect(screen.getByText(text)).toBeInTheDocument();
  });

  it.each<[TrendStatus, string, string]>([
    ['up', '↑', 'Tăng'],
    ['down', '↓', 'Giảm'],
    ['stable', '→', 'Ổn định'],
    ['insufficient', '◌', 'Chưa đủ dữ liệu'],
  ])('TrendBadge hiển thị cả ký hiệu lẫn chữ cho %s', (status, symbol, text) => {
    render(<TrendBadge status={status} deltaPct={status === 'up' ? 9.5 : null} />);
    expect(screen.getByText(symbol)).toBeInTheDocument();
    expect(screen.getByText(text)).toBeInTheDocument();
  });

  it('EmptyState hiển thị đúng chuỗi empty_reason theo metrics-definition.md mục 8', () => {
    const { rerender } = render(<EmptyState emptyReason="no_topic_needs_review" />);
    expect(
      screen.getByText('Hiện chưa có chủ đề nào cần ôn gấp. Hãy tiếp tục duy trì!'),
    ).toBeInTheDocument();

    rerender(<EmptyState emptyReason="insufficient_data" />);
    expect(screen.getByText('Chưa đủ dữ liệu để gợi ý. Hãy làm thêm bài tập.')).toBeInTheDocument();
  });

  it('DataSourceTag hiển thị nhãn Dữ liệu thử nghiệm (NFR07)', () => {
    render(<DataSourceTag />);
    expect(screen.getByText('Dữ liệu thử nghiệm')).toBeInTheDocument();
  });

  it('AlertBanner hiển thị thông báo tiếng Việt và danh sách lỗi từng trường (NFR08)', () => {
    const err = new ApiError(422, 'validation_error', 'Dữ liệu không hợp lệ.', [
      { field: 'score', message: 'Điểm vượt quá điểm tối đa.' },
    ]);
    const onRetry = vi.fn();
    render(<AlertBanner error={err} onRetry={onRetry} />);

    expect(screen.getByRole('alert')).toHaveTextContent('Dữ liệu không hợp lệ.');
    expect(screen.getByText(/Điểm vượt quá điểm tối đa/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});

describe('QueryStateBoundary tích hợp TanStack Query', () => {
  function DemoQueryConsumer({ fetcher }: { fetcher: () => Promise<string[]> }) {
    const query = useQuery({
      queryKey: ['demo-boundary'],
      queryFn: fetcher,
      retry: false,
    });
    return (
      <QueryStateBoundary
        query={query}
        isEmpty={(items) => items.length === 0}
        emptyProps={{ emptyReason: 'insufficient_data' }}
      >
        {(items) => <div>Đã tải {items.length} mục</div>}
      </QueryStateBoundary>
    );
  }

  function renderWithQuery(fetcher: () => Promise<string[]>) {
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    return render(
      <QueryClientProvider client={client}>
        <DemoQueryConsumer fetcher={fetcher} />
      </QueryClientProvider>,
    );
  }

  it('hiển thị trạng thái đang tải rồi render dữ liệu khi thành công', async () => {
    renderWithQuery(() => Promise.resolve(['A', 'B']));
    expect(screen.getByRole('status', { name: 'Đang tải dữ liệu...' })).toBeInTheDocument();
    expect(await screen.findByText('Đã tải 2 mục')).toBeInTheDocument();
  });

  it('hiển thị AlertBanner khi query lỗi', async () => {
    renderWithQuery(() => Promise.reject(new ApiError(500, 'internal_error', 'Lỗi máy chủ')));
    expect(await screen.findByRole('alert')).toHaveTextContent('Lỗi máy chủ');
  });

  it('hiển thị EmptyState khi danh sách rỗng', async () => {
    renderWithQuery(() => Promise.resolve([]));
    expect(
      await screen.findByText('Chưa đủ dữ liệu để gợi ý. Hãy làm thêm bài tập.'),
    ).toBeInTheDocument();
  });
});
