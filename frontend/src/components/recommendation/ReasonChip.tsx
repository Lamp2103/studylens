import type { ReasonCode } from '../../types';
import { REASON_CODE_TEXT } from '../../utils';
import styles from './ReasonChip.module.css';

export interface ReasonChipProps {
  code: ReasonCode;
}

const REASON_SYMBOL: Record<ReasonCode, string> = {
  low_average: '!',
  many_wrong_answers: '×',
  declining_trend: '↓',
};

/** Thẻ nhãn ngắn cho từng mã lý do kích hoạt gợi ý (FR06, NFR05, NFR11). */
export function ReasonChip({ code }: ReasonChipProps) {
  return (
    <span className={`${styles.chip} ${styles[code]}`} data-reason-code={code}>
      <span aria-hidden="true">{REASON_SYMBOL[code]}</span>
      <span>{REASON_CODE_TEXT[code]}</span>
    </span>
  );
}
