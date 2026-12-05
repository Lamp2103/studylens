/**
 * API xác thực người dùng: POST /auth/login, POST /auth/logout, GET /auth/me (FR01, FR12).
 * Backend hỗ trợ POST /auth/logout để thu hồi jti của JWT trong bộ nhớ;
 * phía client xóa token cục bộ ngay lập tức và gửi yêu cầu thu hồi token lên server.
 */
import { mockCurrentUser, mockErrors, mockLoginResponse } from '../mocks';
import type { LoginRequest, LoginResponse, User } from '../types';
import {
  ApiError,
  apiRequest,
  clearAccessToken,
  getAccessToken,
  getApiBaseUrl,
  isMockModeEnabled,
  setAccessToken,
} from './client';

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

/** Đăng xuất khỏi hệ thống: xóa JWT cục bộ ngay lập tức và gọi POST /auth/logout để thu hồi token trên Backend (FR12). */
export async function logout(): Promise<void> {
  const token = getAccessToken();
  clearAccessToken();

  if (!token || isMockModeEnabled()) {
    return;
  }

  try {
    await fetch(`${getApiBaseUrl()}/auth/logout`, {
      method: 'POST',
      headers: {
        Accept: 'application/json',
        Authorization: `Bearer ${token}`,
      },
    });
  } catch {
    // Bỏ qua lỗi mạng khi đăng xuất vì phiên phía client đã được xóa an toàn
  }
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
