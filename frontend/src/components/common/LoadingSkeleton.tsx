import styles from './LoadingSkeleton.module.css';

export interface LoadingSkeletonProps {
  variant?: 'card' | 'chart' | 'table' | 'list';
  count?: number;
  label?: string;
}

/** Khung chờ tải dữ liệu đồng bộ với trạng thái isPending của TanStack Query. */
export function LoadingSkeleton({
  variant = 'list',
  count = 3,
  label = 'Đang tải dữ liệu...',
}: LoadingSkeletonProps) {
  const items = Array.from({ length: count }, (_, idx) => idx);
  const containerClass = variant === 'card' ? styles.cardGrid : styles.wrapper;

  return (
    <div className={containerClass} role="status" aria-live="polite" aria-label={label}>
      {items.map((idx) => (
        <div key={idx} className={`${styles.block} ${styles[variant]}`} />
      ))}
    </div>
  );
}
