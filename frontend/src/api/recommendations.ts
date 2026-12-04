/**
 * API Phân tích điểm mạnh/yếu & Gợi ý ôn tập có giải thích:
 * GET /analysis/strengths-weaknesses (FR04), GET /recommendations (FR05, FR06).
 */
import { mockRecommendations, mockStrengthsWeaknesses } from '../mocks';
import type { RecommendationList, StrengthsWeaknesses } from '../types';
import { apiRequest } from './client';

export function getStrengthsWeaknesses(): Promise<StrengthsWeaknesses> {
  return apiRequest<StrengthsWeaknesses>('/analysis/strengths-weaknesses', {
    method: 'GET',
    auth: true,
    mock: () => mockStrengthsWeaknesses,
  });
}

export function getRecommendations(): Promise<RecommendationList> {
  return apiRequest<RecommendationList>('/recommendations', {
    method: 'GET',
    auth: true,
    mock: () => mockRecommendations,
  });
}
