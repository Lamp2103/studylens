import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import {
  ApiError,
  clearAccessToken,
  getAccessToken,
  getDashboardSummary,
  getRecommendations,
  getTopicResults,
  getTopics,
  login,
  logout,
  setAccessToken,
  setUnauthorizedHandler,
} from '../api';
import { mockDashboardSummary, mockErrors, mockLoginResponse } from '../mocks';

describe('Tầng gọi API StudyLens (W3-A1)', () => {
  const originalFetch = globalThis.fetch;

  beforeEach(() => {
    clearAccessToken();
    setUnauthorizedHandler(null);
  });

  afterEach(() => {
    globalThis.fetch = originalFetch;
    setUnauthorizedHandler(null);
    clearAccessToken();
    vi.restoreAllMocks();
  });

  it('tự động đính kèm Bearer JWT và gọi đúng endpoint không có tiền tố /api', async () => {
    setAccessToken('jwt-demo-token');
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockDashboardSummary), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    );
    globalThis.fetch = fetchMock;

    const summary = await getDashboardSummary();

    expect(summary.course.code).toBe(mockDashboardSummary.course.code);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe('http://127.0.0.1:8000/dashboard/summary');
    expect((init.headers as Record<string, string>).Authorization).toBe('Bearer jwt-demo-token');
  });

  it('xử lý HTTP 401: xóa token, gọi handler chuyển trang /login và ném ApiError chuẩn', async () => {
    setAccessToken('expired-token');
    const onUnauthorized = vi.fn();
    setUnauthorizedHandler(onUnauthorized);

    globalThis.fetch = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockErrors.unauthorized), {
        status: 401,
        headers: { 'Content-Type': 'application/json' },
      }),
    );

    await expect(getTopics()).rejects.toMatchObject({
      name: 'ApiError',
      status: 401,
      code: 'unauthorized',
      message: mockErrors.unauthorized.error.message,
    });

    expect(getAccessToken()).toBeNull();
    expect(onUnauthorized).toHaveBeenCalledTimes(1);
  });

  it('bóc tách đúng lỗi 422 validation_error kèm danh sách fields (NFR08)', async () => {
    setAccessToken('valid-token');
    globalThis.fetch = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockErrors.validation), {
        status: 422,
        headers: { 'Content-Type': 'application/json' },
      }),
    );

    let caught: unknown;
    try {
      await getTopicResults(4);
    } catch (err) {
      caught = err;
    }

    expect(caught).toBeInstanceOf(ApiError);
    const apiErr = caught as ApiError;
    expect(apiErr.status).toBe(422);
    expect(apiErr.code).toBe('validation_error');
    expect(apiErr.fields).toEqual(mockErrors.validation.error.fields);
  });

  it('chuyển sang dữ liệu mock khi truyền fallbackToMockOnNetworkError=true và lỗi mạng', async () => {
    globalThis.fetch = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'));

    const recs = await getRecommendations({ fallbackToMockOnNetworkError: true });
    expect(recs.items.length).toBeGreaterThan(0);
  });

  it('báo lỗi ApiError rõ ràng khi mất kết nối ở chế độ API thật mặc định (NFR08)', async () => {
    globalThis.fetch = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'));

    await expect(getDashboardSummary()).rejects.toMatchObject({
      name: 'ApiError',
      status: 0,
      code: 'internal_error',
    });
  });

  it('login lưu token và logout xóa token cục bộ (stateless JWT)', async () => {
    globalThis.fetch = vi.fn().mockResolvedValueOnce(
      new Response(JSON.stringify(mockLoginResponse), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    );

    const res = await login({ username: 'sv02', password: 'Demo@123' });
    expect(res.user.username).toBe('sv02');
    expect(getAccessToken()).toBe(mockLoginResponse.access_token);

    logout();
    expect(getAccessToken()).toBeNull();
  });
});
