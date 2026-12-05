/**
 * API Chủ đề & Cập nhật kết quả: GET /topics, GET /topics/{topic_id}/results, POST /results (FR03, FR08).
 */
import { buildMockResultCreated, getMockTopicResults, mockTopicList } from '../mocks';
import type { ResultCreate, ResultCreated, TopicList, TopicResults } from '../types';
import { ApiError, apiRequest } from './client';

export function getTopics(): Promise<TopicList> {
  return apiRequest<TopicList>('/topics', {
    method: 'GET',
    auth: true,
    mock: () => mockTopicList,
  });
}

export function getTopicResults(topicId: number): Promise<TopicResults> {
  return apiRequest<TopicResults>(`/topics/${topicId}/results`, {
    method: 'GET',
    auth: true,
    mock: () => {
      const data = getMockTopicResults(topicId);
      if (!data) {
        throw new ApiError(404, 'not_found', `Không tìm thấy chủ đề #${topicId}.`);
      }
      return data;
    },
  });
}

export function createResult(
  payload: ResultCreate,
  options: { fallbackToMockOnNetworkError?: boolean } = {},
): Promise<ResultCreated> {
  return apiRequest<ResultCreated>('/results', {
    method: 'POST',
    body: payload,
    auth: true,
    mock: () => buildMockResultCreated(payload),
    fallbackToMockOnNetworkError: options.fallbackToMockOnNetworkError ?? false,
  });
}
