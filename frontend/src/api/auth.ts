/**
 * API xác thực người dùng: POST /auth/login, GET /auth/me và đăng xuất stateless (FR01, FR12).
 * Backend dùng JWT không có trạng thái (không có endpoint POST /auth/logout),
 * nên đăng xuất xóa token phía client và xóa toàn bộ cache dữ liệu.
 */
import { mockCurrentUser, mockErrors, mockLoginResponse } from '../mocks';
import type { LoginRequest, LoginResponse, User } from '../types';
import { ApiError, apiRequest, clearAccessToken, setAccessToken } from './client';

export interface AuthRequestOptions {
  fallbackToMockOnNetworkError?: boolean;
}

/** Đăng nhập và lưu Bearer JWT vào bộ nhớ cục bộ khi thành công. */
export async function login(
  payload: LoginRequest,
  options: AuthRequestOptions = {},
): Promise<LoginResponse> {
  const response = await apiRequest<LoginResponse>('/auth/login', {
    method: 'POST',
    body: payload,
    auth: false,
    fallbackToMockOnNetworkError: options.fallbackToMockOnNetworkError ?? false,
    mock: () => {
      if (payload.password !== 'Demo@123' || !payload.username.trim()) {
        const err = mockErrors.invalidCredentials.error;
        throw new ApiError(401, err.code, err.message, err.fields);
      }
      return {
        ...mockLoginResponse,
        user: {
          ...mockLoginResponse.user,
          username: payload.username.trim(),
        },
      };
    },
  });

  setAccessToken(response.access_token);
  return response;
}

/** Đăng xuất khỏi hệ thống: xóa JWT cục bộ (FR12). */
export function logout(): void {
  clearAccessToken();
}

/** Lấy thông tin người đang đăng nhập để khôi phục phiên khi tải lại trang. */
export function getCurrentUser(options: AuthRequestOptions = {}): Promise<User> {
  return apiRequest<User>('/auth/me', {
    method: 'GET',
    auth: true,
    fallbackToMockOnNetworkError: options.fallbackToMockOnNetworkError ?? false,
    mock: () => mockCurrentUser,
  });
}
