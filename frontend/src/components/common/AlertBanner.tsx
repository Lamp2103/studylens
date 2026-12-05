import { ApiError } from '../../api';
import type { FieldError } from '../../types';
import styles from './AlertBanner.module.css';

export interface AlertBannerProps {
  variant?: 'error' | 'success' | 'info';
  message?: string;
  error?: unknown;
  fields?: FieldError[];
  onRetry?: () => void;
  isRetrying?: boolean;
}

const VARIANT_SYMBOL: Record<'error' | 'success' | 'info', string> = {
  error: '!',
  success: '✓',
  info: 'ⓘ',
};

function resolveErrorMessage(error: unknown, fallback?: string): string {
  if (fallback) return fallback;
  if (error instanceof ApiError) return error.message;
  if (error instanceof Error && error.message) return error.message;
  return 'Đã xảy ra lỗi không xác định. Vui lòng thử lại.';
}

/**
 * Hộp thông báo chuẩn hóa cho lỗi API (401/404/409/422/500) và phản hồi thao tác (NFR08).
 */
export function AlertBanner({
  variant = 'error',
  message,
  error,
  fields,
  onRetry,
  isRetrying = false,
}: AlertBannerProps) {
  const displayMessage = resolveErrorMessage(error, message);
  const resolvedFields = fields ?? (error instanceof ApiError ? error.fields : undefined);

  return (
    <div
      className={`${styles.banner} ${styles[variant]}`}
      role={variant === 'error' ? 'alert' : 'status'}
    >
      <div className={styles.row}>
        <div className={styles.messageGroup}>
          <span className={styles.icon} aria-hidden="true">
            [{VARIANT_SYMBOL[variant]}]
          </span>
          <span>{displayMessage}</span>
        </div>
        {onRetry && (
          <button type="button" className={styles.retryBtn} onClick={onRetry} disabled={isRetrying}>
            {isRetrying ? 'Đang thử lại...' : 'Thử lại'}
          </button>
        )}
      </div>

      {resolvedFields && resolvedFields.length > 0 && (
        <ul className={styles.fieldList}>
          {resolvedFields.map((item) => (
            <li key={`${item.field}-${item.message}`}>
              <strong>{item.field}:</strong> {item.message}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
