/**
 * API Phân tích điểm mạnh/yếu & Gợi ý ôn tập có giải thích:
 * GET /analysis/strengths-weaknesses (FR04), GET /recommendations (FR05, FR06).
 */
import { mockRecommendations, mockStrengthsWeaknesses } from '../mocks';
import type { RecommendationList, StrengthsWeaknesses } from '../types';
import { apiRequest } from './client';

export interface GetRecommendationsOptions {
  /**
   * Mặc định false (W4-A1): gọi API thật GET /recommendations và báo lỗi rõ nếu mất kết nối (NFR08).
   * Chỉ dùng mock khi bật VITE_USE_MOCKS=true hoặc truyền tường minh fallbackToMockOnNetworkError=true.
   */
  fallbackToMockOnNetworkError?: boolean;
  signal?: AbortSignal;
}

export function getStrengthsWeaknesses(): Promise<StrengthsWeaknesses> {
  return apiRequest<StrengthsWeaknesses>('/analysis/strengths-weaknesses', {
    method: 'GET',
    auth: true,
    mock: () => mockStrengthsWeaknesses,
  });
}

export function getRecommendations(
  options: GetRecommendationsOptions = {},
): Promise<RecommendationList> {
  return apiRequest<RecommendationList>('/recommendations', {
    method: 'GET',
    auth: true,
    mock: () => mockRecommendations,
    fallbackToMockOnNetworkError: options.fallbackToMockOnNetworkError ?? false,
    signal: options.signal,
  });
}
