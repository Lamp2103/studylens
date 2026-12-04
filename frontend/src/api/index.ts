/**
 * Điểm xuất tập trung cho tầng gọi API và khóa truy vấn TanStack Query.
 */
export * from './auth';
export * from './client';
export * from './dashboard';
export * from './progress';
export * from './recommendations';
export * from './topics';

/** Khóa truy vấn thống nhất dùng cho TanStack Query (tiện invalidate sau POST /results). */
export const queryKeys = {
  currentUser: ['auth', 'me'] as const,
  dashboardSummary: ['dashboard', 'summary'] as const,
  topics: ['topics'] as const,
  topicResults: (topicId: number) => ['topics', topicId, 'results'] as const,
  strengthsWeaknesses: ['analysis', 'strengths-weaknesses'] as const,
  recommendations: ['recommendations'] as const,
  weeklyProgress: ['progress', 'weekly'] as const,
};
