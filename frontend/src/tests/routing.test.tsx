import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AppRoutes } from '../routes';

describe('Định tuyến cơ bản cho 5 trang StudyLens (W1-A3)', () => {
  it.each([
    ['/login', 'Đăng nhập StudyLens'],
    ['/', 'Dashboard tổng quan'],
    ['/topics', 'Chi tiết chủ đề'],
    ['/topics/5', 'Chi tiết chủ đề #5'],
    ['/progress/weekly', 'Tiến bộ theo tuần'],
    ['/recommendations', 'Gợi ý ôn tập cá nhân hóa'],
  ])('hiển thị đúng tiêu đề cho đường dẫn %s', (path, expectedHeading) => {
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={[path]}>
          <AppRoutes />
        </MemoryRouter>
      </QueryClientProvider>,
    );

    expect(screen.getByRole('heading', { level: 1, name: expectedHeading })).toBeInTheDocument();
  });
});
