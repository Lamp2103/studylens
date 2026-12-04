import { SYNTHETIC_DATA_LABEL } from '../../utils';
import styles from './DataSourceTag.module.css';

export interface DataSourceTagProps {
  label?: string;
}

/** Nhãn minh bạch nguồn dữ liệu mô phỏng theo NFR07. */
export function DataSourceTag({ label = SYNTHETIC_DATA_LABEL }: DataSourceTagProps) {
  return (
    <span className={styles.tag}>
      <span aria-hidden="true">ⓘ</span>
      <span>{label}</span>
    </span>
  );
}
