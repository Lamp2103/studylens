import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AuthProvider } from '../context';
import { mockCurrentUser } from '../mocks';
import { AppRoutes } from '../routes';

describe('Định tuyến cơ bản cho 5 trang StudyLens (W1-A3, W4-A3)', () => {
  it.each([
    ['/login', 'Đăng nhập StudyLens', null],
    ['/', 'Dashboard tổng quan', mockCurrentUser],
    ['/topics', 'Chi tiết chủ đề', mockCurrentUser],
    ['/topics/5', 'Chi tiết chủ đề #5', mockCurrentUser],
    ['/progress/weekly', 'Tiến bộ theo tuần', mockCurrentUser],
    ['/recommendations', 'Gợi ý ôn tập cá nhân hóa', mockCurrentUser],
  ])('hiển thị đúng tiêu đề cho đường dẫn %s', (path, expectedHeading, initialUser) => {
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={[path]}>
          <AuthProvider initialUser={initialUser}>
            <AppRoutes />
          </AuthProvider>
        </MemoryRouter>
      </QueryClientProvider>,
    );

    expect(screen.getByRole('heading', { level: 1, name: expectedHeading })).toBeInTheDocument();
  });
});
