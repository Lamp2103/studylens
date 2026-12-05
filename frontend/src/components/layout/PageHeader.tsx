import type { ReactNode } from 'react';
import { useOptionalAuth } from '../../context';
import { DataSourceTag } from '../common';
import styles from './PageHeader.module.css';

export interface PageHeaderProps {
  title: string;
  subtitle?: string;
  /** Ghi đè hiển thị nhãn "Dữ liệu thử nghiệm"; mặc định tự động đọc từ user.is_synthetic (NFR07). */
  isSynthetic?: boolean;
  actions?: ReactNode;
}

/**
 * Phần đầu trang chuẩn hóa trên mọi màn hình sau đăng nhập.
 * Đảm bảo tiêu đề <h1>, phụ đề và nhãn "Dữ liệu thử nghiệm" hiển thị nhất quán (NFR04, NFR07).
 */
export function PageHeader({ title, subtitle, isSynthetic, actions }: PageHeaderProps) {
  const auth = useOptionalAuth();
  const showSyntheticTag = isSynthetic ?? Boolean(auth?.user?.is_synthetic);

  return (
    <header className={styles.header}>
      <div className={styles.titleGroup}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>{title}</h1>
          {showSyntheticTag && <DataSourceTag />}
        </div>
        {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
      </div>

      {actions && <div className={styles.actions}>{actions}</div>}
    </header>
  );
}
