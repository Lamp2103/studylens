import type { ReactNode } from 'react';
import styles from './KpiCard.module.css';

export interface KpiCardProps {
  title: string;
  value: ReactNode;
  subtext?: string;
  badge?: ReactNode;
}

/** Thẻ hiển thị 1 chỉ số tổng quan trên Dashboard (FR02). */
export function KpiCard({ title, value, subtext, badge }: KpiCardProps) {
  return (
    <article className={styles.card}>
      <div className={styles.header}>
        <span className={styles.title}>{title}</span>
      </div>
      <div className={styles.value}>{value}</div>
      {subtext && <p className={styles.subtext}>{subtext}</p>}
      {badge && <div className={styles.footer}>{badge}</div>}
    </article>
  );
}
