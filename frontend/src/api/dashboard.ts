/**
 * API Dashboard tổng quan: GET /dashboard/summary (FR02).
 */
import { mockDashboardSummary } from '../mocks';
import type { DashboardSummary } from '../types';
import { apiRequest } from './client';

export function getDashboardSummary(): Promise<DashboardSummary> {
  return apiRequest<DashboardSummary>('/dashboard/summary', {
    method: 'GET',
    auth: true,
    mock: () => mockDashboardSummary,
  });
}
