import type { ReactNode } from 'react';
import type { RecommendationEmptyReason } from '../../types';
import { EMPTY_REASON_TEXT } from '../../utils';
import styles from './EmptyState.module.css';

export interface EmptyStateProps {
  title?: string;
  description?: string;
  emptyReason?: RecommendationEmptyReason;
  action?: ReactNode;
}

/**
 * Hiển thị trạng thái rỗng rõ ràng (hỗ trợ sẵn empty_reason theo metrics-definition.md mục 8).
 */
export function EmptyState({ title, description, emptyReason, action }: EmptyStateProps) {
  const resolvedTitle =
    title ??
    (emptyReason === 'no_topic_needs_review'
      ? 'Không có chủ đề cần ôn gấp'
      : emptyReason === 'insufficient_data'
        ? 'Chưa đủ dữ liệu'
        : 'Chưa có dữ liệu');

  const resolvedDescription =
    description ?? (emptyReason ? EMPTY_REASON_TEXT[emptyReason] : undefined);

  const icon = emptyReason === 'no_topic_needs_review' ? '✓' : '—';

  return (
    <div className={styles.container} role="status">
      <span className={styles.icon} aria-hidden="true">
        {icon}
      </span>
      <h2 className={styles.title}>{resolvedTitle}</h2>
      {resolvedDescription && <p className={styles.description}>{resolvedDescription}</p>}
      {action && <div className={styles.action}>{action}</div>}
    </div>
  );
}
