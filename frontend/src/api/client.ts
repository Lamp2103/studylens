/**
 * HTTP API Client dùng chung cho toàn bộ ứng dụng StudyLens.
 * - Tự động đính kèm Bearer JWT cho các endpoint yêu cầu đăng nhập (FR01).
 * - Chuẩn hóa lỗi theo khuôn mẫu {"error": {"code", "message", "fields"}} (NFR08).
 * - Xử lý HTTP 401: xóa token và chuyển về trang /login (FR01, FR12).
 * - Hỗ trợ chế độ mock (VITE_USE_MOCKS=true) hoặc tự động fallback mock khi backend chưa sẵn sàng.
 */
import type { ErrorCode, ErrorResponse, FieldError } from '../types';

export const ACCESS_TOKEN_STORAGE_KEY = 'studylens_access_token';
export const DEFAULT_API_BASE_URL = 'http://127.0.0.1:8000';

export class ApiError extends Error {
  readonly status: number;
  readonly code: ErrorCode;
  readonly fields?: FieldError[];

  constructor(status: number, code: ErrorCode, message: string, fields?: FieldError[]) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.fields = fields;
  }
}

type UnauthorizedHandler = () => void;

let customUnauthorizedHandler: UnauthorizedHandler | null = null;

/** Đăng ký hàm xử lý tùy chỉnh khi nhận 401 (ví dụ navigate('/login') hoặc spy trong test). */
export function setUnauthorizedHandler(handler: UnauthorizedHandler | null): void {
  customUnauthorizedHandler = handler;
}

function defaultUnauthorizedHandler(): void {
  if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
    window.location.assign('/login');
  }
}

export function getApiBaseUrl(): string {
  const configured = import.meta.env.VITE_API_BASE_URL;
  if (typeof configured === 'string' && configured.trim().length > 0) {
    return configured.trim().replace(/\/+$/, '');
  }
  return DEFAULT_API_BASE_URL;
}

export function isMockModeEnabled(): boolean {
  return import.meta.env.VITE_USE_MOCKS === 'true';
}

export function getAccessToken(): string | null {
  try {
    return window.localStorage.getItem(ACCESS_TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setAccessToken(token: string): void {
  try {
    window.localStorage.setItem(ACCESS_TOKEN_STORAGE_KEY, token);
  } catch {
    // Bỏ qua nếu môi trường chặn localStorage
  }
}

export function clearAccessToken(): void {
  try {
    window.localStorage.removeItem(ACCESS_TOKEN_STORAGE_KEY);
  } catch {
    // Bỏ qua nếu môi trường chặn localStorage
  }
}

function handleUnauthorized(): void {
  clearAccessToken();
  if (customUnauthorizedHandler) {
    customUnauthorizedHandler();
  } else {
    defaultUnauthorizedHandler();
  }
}

function isStructuredErrorResponse(payload: unknown): payload is ErrorResponse {
  if (typeof payload !== 'object' || payload === null || !('error' in payload)) {
    return false;
  }
  const err = (payload as { error?: unknown }).error;
  return (
    typeof err === 'object' &&
    err !== null &&
    typeof (err as { code?: unknown }).code === 'string' &&
    typeof (err as { message?: unknown }).message === 'string'
  );
}

export interface ApiRequestOptions<T> {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
  body?: unknown;
  /** Mặc định true: đính kèm Bearer token và xử lý 401 tự động. */
  auth?: boolean;
  /** Hàm trả về dữ liệu mock khi VITE_USE_MOCKS=true hoặc khi backend chưa sẵn sàng. */
  mock?: () => T | Promise<T>;
  /** Cho phép tự động chuyển sang mock nếu gặp lỗi mạng (backend chưa chạy). Mặc định true khi có `mock`. */
  fallbackToMockOnNetworkError?: boolean;
  signal?: AbortSignal;
}

/**
 * Gửi yêu cầu HTTP tới StudyLens Backend theo hợp đồng OpenAPI (không có tiền tố /api).
 */
export async function apiRequest<T>(path: string, options: ApiRequestOptions<T> = {}): Promise<T> {
  const {
    method = 'GET',
    body,
    auth = true,
    mock,
    fallbackToMockOnNetworkError = true,
    signal,
  } = options;

  if (isMockModeEnabled() && mock) {
    return await mock();
  }

  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  const url = `${getApiBaseUrl()}${normalizedPath}`;

  const headers: Record<string, string> = {
    Accept: 'application/json',
  };

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
  }

  if (auth) {
    const token = getAccessToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  let response: Response;
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal,
    });
  } catch {
    if (mock && fallbackToMockOnNetworkError) {
      return await mock();
    }
    throw new ApiError(
      0,
      'internal_error',
      'Không thể kết nối tới máy chủ StudyLens. Vui lòng kiểm tra lại kết nối hoặc backend.',
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const contentType = response.headers.get('content-type') ?? '';
  const hasJson = contentType.includes('application/json');
  const payload: unknown = hasJson ? await response.json().catch(() => null) : null;

  if (!response.ok) {
    if (response.status === 401 && auth) {
      handleUnauthorized();
    }

    if (isStructuredErrorResponse(payload)) {
      throw new ApiError(
        response.status,
        payload.error.code,
        payload.error.message,
        payload.error.fields,
      );
    }

    const fallbackCode: ErrorCode =
      response.status === 401
        ? 'unauthorized'
        : response.status === 404
          ? 'not_found'
          : response.status === 422
            ? 'validation_error'
            : response.status === 409
              ? 'assessment_not_assigned'
              : 'internal_error';

    throw new ApiError(
      response.status,
      fallbackCode,
      'Đã xảy ra lỗi khi tải dữ liệu từ máy chủ. Vui lòng thử lại.',
    );
  }

  return payload as T;
}
