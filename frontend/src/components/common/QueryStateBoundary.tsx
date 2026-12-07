import type { ReactNode } from 'react';
import type { UseQueryResult } from '@tanstack/react-query';
import { AlertBanner } from './AlertBanner';
import { EmptyState, type EmptyStateProps } from './EmptyState';
import { LoadingSkeleton, type LoadingSkeletonProps } from './LoadingSkeleton';

export interface QueryStateBoundaryProps<T> {
  query: UseQueryResult<T, Error>;
  loadingVariant?: LoadingSkeletonProps['variant'];
  loadingCount?: number;
  isEmpty?: (data: T) => boolean;
  emptyProps?: EmptyStateProps | ((data: T) => EmptyStateProps);
  children: (data: T) => ReactNode;
}

/**
 * Ranh giới xử lý thống nhất 3 trạng thái của TanStack Query:
 * đang tải (LoadingSkeleton), lỗi kèm nút thử lại (AlertBanner), và rỗng (EmptyState).
 */
export function QueryStateBoundary<T>({
  query,
  loadingVariant = 'list',
  loadingCount = 3,
  isEmpty,
  emptyProps,
  children,
}: QueryStateBoundaryProps<T>) {
  if (query.isPending) {
    return <LoadingSkeleton variant={loadingVariant} count={loadingCount} />;
  }

  if (query.isError) {
    return (
      <AlertBanner
        variant="error"
        error={query.error}
        onRetry={() => void query.refetch()}
        isRetrying={query.isRefetching}
      />
    );
  }

  const data = query.data;
  if (data === undefined || (isEmpty && isEmpty(data))) {
    const resolvedEmpty =
      typeof emptyProps === 'function' && data !== undefined ? emptyProps(data) : emptyProps;
    return <EmptyState {...(typeof resolvedEmpty === 'object' ? resolvedEmpty : {})} />;
  }

  return <>{children(data)}</>;
}
