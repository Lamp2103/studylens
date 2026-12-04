/**
 * API Tiến bộ theo tuần: GET /progress/weekly (FR07).
 */
import { mockWeeklyProgress } from '../mocks';
import type { WeeklyProgress } from '../types';
import { apiRequest } from './client';

export function getWeeklyProgress(): Promise<WeeklyProgress> {
  return apiRequest<WeeklyProgress>('/progress/weekly', {
    method: 'GET',
    auth: true,
    mock: () => mockWeeklyProgress,
  });
}
