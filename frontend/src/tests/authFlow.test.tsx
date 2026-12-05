import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import * as api from '../api';
import { clearAccessToken, getAccessToken, setAccessToken } from '../api';
import { AuthProvider } from '../context';
import {
  mockCurrentUser,
  mockDashboardSummary,
  mockErrors,
  mockLoginResponse,
  mockRecommendations,
  mockTopicList,
} from '../mocks';
import { AppRoutes } from '../routes';

function renderApp(initialEntries: string[], initialUser?: typeof mockCurrentUser | null) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  const clearSpy = vi.spyOn(queryClient, 'clear');

  const view = render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={initialEntries}>
        <AuthProvider initialUser={initialUser}>
          <AppRoutes />
        </AuthProvider>
      </MemoryRouter>
    </QueryClientProvider>,
  );

  return { ...view, queryClient, clearSpy };
}

describe('Luồng đăng nhập, bảo vệ route và đăng xuất (W4-A3, FR01, FR12, NFR06)', () => {
  const originalFetch = globalThis.fetch;

  afterEach(() => {
    globalThis.fetch = originalFetch;
    clearAccessToken();
    vi.restoreAllMocks();
  });

  it.each(['/', '/topics', '/progress/weekly', '/recommendations'])(
    'chặn truy cập %s khi chưa đăng nhập và chuyển về /login',
    (protectedPath) => {
      renderApp([protectedPath], null);

      expect(
        screen.getByRole('heading', { level: 1, name: 'Đăng nhập StudyLens' }),
      ).toBeInTheDocument();
    },
  );

  it('hiển thị thông báo lỗi rõ ràng khi sai mật khẩu (401 invalid_credentials)', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockErrors.invalidCredentials), {
        status: 401,
        headers: { 'Content-Type': 'application/json' },
      }),
    );

    renderApp(['/login'], null);

    fireEvent.change(screen.getByLabelText('Tên đăng nhập'), { target: { value: 'sv02' } });
    fireEvent.change(screen.getByLabelText('Mật khẩu'), { target: { value: 'SaiMatKhau' } });
    fireEvent.click(screen.getByRole('button', { name: 'Đăng nhập' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      mockErrors.invalidCredentials.error.message,
    );
    expect(getAccessToken()).toBeNull();
  });

  it('đăng nhập thành công vào Dashboard và đăng xuất xóa token + cache, không còn thấy dữ liệu', async () => {
    vi.spyOn(api, 'getDashboardSummary').mockResolvedValue(mockDashboardSummary);
    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendations);
    const fetchMock = vi.fn().mockImplementation((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith('/auth/logout')) {
        return Promise.resolve(new Response(null, { status: 204 }));
      }
      return Promise.resolve(
        new Response(JSON.stringify(mockLoginResponse), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      );
    });
    globalThis.fetch = fetchMock;

    const { clearSpy, unmount } = renderApp(['/login'], null);

    fireEvent.change(screen.getByLabelText('Tên đăng nhập'), { target: { value: 'sv02' } });
    fireEvent.change(screen.getByLabelText('Mật khẩu'), { target: { value: 'Demo@123' } });
    fireEvent.click(screen.getByRole('button', { name: 'Đăng nhập' }));

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Dashboard tổng quan' }),
    ).toBeInTheDocument();
    expect(getAccessToken()).toBe(mockLoginResponse.access_token);
    expect(screen.getByText(mockLoginResponse.user.display_name)).toBeInTheDocument();

    // Nhấn Đăng xuất (FR12) -> phải gọi POST /auth/logout kèm Bearer token và xóa token cục bộ
    fireEvent.click(screen.getByRole('button', { name: 'Đăng xuất' }));

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Đăng nhập StudyLens' }),
    ).toBeInTheDocument();
    expect(getAccessToken()).toBeNull();
    expect(clearSpy).toHaveBeenCalled();
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringMatching(/\/auth\/logout$/),
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({
          Authorization: `Bearer ${mockLoginResponse.access_token}`,
        }),
      }),
    );

    // Mở lại Dashboard sau đăng xuất (giả lập quay lại bằng Back) -> vẫn bị chặn về /login
    unmount();
    renderApp(['/']);
    expect(
      screen.getByRole('heading', { level: 1, name: 'Đăng nhập StudyLens' }),
    ).toBeInTheDocument();
    expect(screen.queryByText('Dashboard tổng quan')).not.toBeInTheDocument();
  });

  it('khôi phục phiên hợp lệ qua GET /auth/me khi đã có token trong localStorage', async () => {
    setAccessToken('valid-saved-token');
    vi.spyOn(api, 'getCurrentUser').mockResolvedValue(mockCurrentUser);
    vi.spyOn(api, 'getDashboardSummary').mockResolvedValue(mockDashboardSummary);
    vi.spyOn(api, 'getTopics').mockResolvedValue(mockTopicList);
    vi.spyOn(api, 'getRecommendations').mockResolvedValue(mockRecommendations);

    renderApp(['/']);

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Dashboard tổng quan' }),
    ).toBeInTheDocument();
    expect(screen.getByText(mockCurrentUser.display_name)).toBeInTheDocument();
  });
});
