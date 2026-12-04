import type { Label } from '../../types';
import { LABEL_SYMBOL, LABEL_TEXT } from '../../utils';
import styles from './StatusBadge.module.css';

export interface StatusBadgeProps {
  label: Label;
  className?: string;
}

/**
 * Nhãn phân loại mức độ chủ đề (Mạnh / Trung bình / Yếu / Chưa đủ dữ liệu / Chưa có dữ liệu).
 * Luôn hiển thị cả ký hiệu lẫn chữ tiếng Việt để đáp ứng NFR11 (không chỉ dựa vào màu sắc).
 */
export function StatusBadge({ label, className }: StatusBadgeProps) {
  const variantClass = styles[label];
  const combinedClass = className
    ? `${styles.badge} ${variantClass} ${className}`
    : `${styles.badge} ${variantClass}`;

  return (
    <span className={combinedClass} data-status={label}>
      <span className={styles.symbol} aria-hidden="true">
        {LABEL_SYMBOL[label]}
      </span>
      <span>{LABEL_TEXT[label]}</span>
    </span>
  );
}
