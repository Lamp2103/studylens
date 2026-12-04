/**
 * API xác thực người dùng: POST /auth/login, POST /auth/logout, GET /auth/me (FR01, FR12).
 */
import { mockCurrentUser, mockErrors, mockLoginResponse } from '../mocks';
import type { LoginRequest, LoginResponse, User } from '../types';
import { ApiError, apiRequest, clearAccessToken, setAccessToken } from './client';

/** Đăng nhập và lưu Bearer JWT vào bộ nhớ cục bộ khi thành công. */
export async function login(payload: LoginRequest): Promise<LoginResponse> {
  const response = await apiRequest<LoginResponse>('/auth/login', {
    method: 'POST',
    body: payload,
    auth: false,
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

/** Đăng xuất khỏi hệ thống và xóa token cục bộ (FR12). */
export async function logout(): Promise<void> {
  try {
    await apiRequest<void>('/auth/logout', {
      method: 'POST',
      auth: true,
      mock: () => undefined,
    });
  } finally {
    clearAccessToken();
  }
}

/** Lấy thông tin người đang đăng nhập để khôi phục phiên khi tải lại trang. */
export function getCurrentUser(): Promise<User> {
  return apiRequest<User>('/auth/me', {
    method: 'GET',
    auth: true,
    mock: () => mockCurrentUser,
  });
}
