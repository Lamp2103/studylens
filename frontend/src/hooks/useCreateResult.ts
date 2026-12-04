import { useMutation, useQueryClient } from '@tanstack/react-query';
import { createResult, queryKeys } from '../api';
import type { ResultCreate, ResultCreated } from '../types';

export interface UseCreateResultOptions {
  /** Mã chủ đề hiện tại (nếu có) để làm mới chi tiết chủ đề tương ứng. */
  topicId?: number;
  onSuccess?: (data: ResultCreated) => void;
}

/**
 * Hook TanStack Query để ghi nhận kết quả bài làm mới (POST /results — FR08).
 * Sau khi lưu thành công, tự động invalidate Dashboard, Chủ đề, Phân tích, Tiến bộ tuần và Gợi ý.
 */
export function useCreateResult(options: UseCreateResultOptions = {}) {
  const queryClient = useQueryClient();

  return useMutation<ResultCreated, Error, ResultCreate>({
    mutationFn: (payload) => createResult(payload),
    onSuccess: async (data) => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.dashboardSummary }),
        queryClient.invalidateQueries({ queryKey: queryKeys.topics }),
        queryClient.invalidateQueries({ queryKey: queryKeys.strengthsWeaknesses }),
        queryClient.invalidateQueries({ queryKey: queryKeys.weeklyProgress }),
        queryClient.invalidateQueries({ queryKey: queryKeys.recommendations }),
        ...(options.topicId !== undefined
          ? [queryClient.invalidateQueries({ queryKey: queryKeys.topicResults(options.topicId) })]
          : []),
      ]);
      options.onSuccess?.(data);
    },
  });
}
