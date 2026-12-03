/**
 * Dữ liệu mẫu chuẩn đồng bộ từ docs/03-api/examples/*.json.
 * Dùng khi bật VITE_USE_MOCKS=true hoặc khi backend chưa sẵn sàng.
 */
import type {
  DashboardSummary,
  ErrorResponse,
  HealthResponse,
  LoginResponse,
  RecommendationList,
  ResultCreate,
  ResultCreated,
  StrengthsWeaknesses,
  TopicList,
  TopicResults,
  User,
  WeeklyProgress,
} from '../types';

import analysisStrengthsWeaknessesJson from './examples/analysis-strengths-weaknesses.json';
import authLoginJson from './examples/auth-login.json';
import authMeJson from './examples/auth-me.json';
import dashboardSummaryJson from './examples/dashboard-summary.json';
import errorInvalidCredentialsJson from './examples/error-invalid-credentials.json';
import errorUnauthorizedJson from './examples/error-unauthorized.json';
import errorValidationJson from './examples/error-validation.json';
import healthJson from './examples/health.json';
import progressWeeklyJson from './examples/progress-weekly.json';
import recommendationsEmptyJson from './examples/recommendations-empty.json';
import recommendationsJson from './examples/recommendations.json';
import resultsCreateResponseJson from './examples/results-create-response.json';
import topicResultsJson from './examples/topic-results.json';
import topicsJson from './examples/topics.json';

export const mockHealth = healthJson as HealthResponse;
export const mockLoginResponse = authLoginJson as LoginResponse;
export const mockCurrentUser = authMeJson as User;
export const mockDashboardSummary = dashboardSummaryJson as DashboardSummary;
export const mockTopicList = topicsJson as TopicList;
export const mockTopicResults = topicResultsJson as TopicResults;
export const mockStrengthsWeaknesses = analysisStrengthsWeaknessesJson as StrengthsWeaknesses;
export const mockRecommendations = recommendationsJson as RecommendationList;
export const mockRecommendationsEmpty = recommendationsEmptyJson as RecommendationList;
export const mockWeeklyProgress = progressWeeklyJson as WeeklyProgress;
export const mockResultCreated = resultsCreateResponseJson as ResultCreated;

export const mockErrors = {
  invalidCredentials: errorInvalidCredentialsJson as ErrorResponse,
  unauthorized: errorUnauthorizedJson as ErrorResponse,
  validation: errorValidationJson as ErrorResponse,
};

/** Trả về chi tiết chủ đề theo topicId ở chế độ mock (nếu không tìm thấy trả null -> 404). */
export function getMockTopicResults(topicId: number): TopicResults | null {
  if (topicId === mockTopicResults.topic.id) {
    return mockTopicResults;
  }
  const found = mockTopicList.items.find((item) => item.id === topicId);
  if (!found) {
    return null;
  }
  return {
    as_of: mockTopicList.as_of,
    current_week: mockTopicResults.current_week,
    topic: found,
    assessments: [],
  };
}

/** Tạo phản hồi giả lập cho POST /results dựa trên payload gửi lên. */
export function buildMockResultCreated(payload: ResultCreate): ResultCreated {
  const maxScore = mockResultCreated.result.max_score;
  const pct = Math.round((payload.score / maxScore) * 1000) / 10;
  return {
    result: {
      ...mockResultCreated.result,
      assessment_id: payload.assessment_id,
      score: payload.score,
      pct: Math.min(100, Math.max(0, pct)),
      wrong_count: payload.wrong_count,
      started_at: payload.started_at ?? null,
      completed_at: payload.completed_at ?? new Date().toISOString(),
      duration_seconds: payload.duration_seconds ?? null,
    },
    recommendations_regenerated: true,
  };
}
