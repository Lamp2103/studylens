import type { DeltaPct, TrendStatus } from '../../types';
import { formatDeltaPct, TREND_SYMBOL, TREND_TEXT } from '../../utils';
import styles from './TrendBadge.module.css';

export interface TrendBadgeProps {
  status: TrendStatus;
  deltaPct?: DeltaPct;
  showDelta?: boolean;
  className?: string;
}

/**
 * Chỉ báo xu hướng (↑ Tăng / ↓ Giảm / → Ổn định / ◌ Chưa đủ dữ liệu) kèm tùy chọn chênh lệch.
 * Tuân thủ NFR11: luôn kèm mũi tên và chữ tiếng Việt.
 */
export function TrendBadge({
  status,
  deltaPct = null,
  showDelta = true,
  className,
}: TrendBadgeProps) {
  const variantClass = styles[status];
  const combinedClass = className
    ? `${styles.badge} ${variantClass} ${className}`
    : `${styles.badge} ${variantClass}`;
  const hasDelta = showDelta && deltaPct !== null && status !== 'insufficient';

  return (
    <span className={combinedClass} data-trend={status}>
      <span className={styles.symbol} aria-hidden="true">
        {TREND_SYMBOL[status]}
      </span>
      <span>{TREND_TEXT[status]}</span>
      {hasDelta && <span className={styles.delta}>({formatDeltaPct(deltaPct)})</span>}
    </span>
  );
}
