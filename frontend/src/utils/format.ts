/**
 * Bảng ánh xạ chữ tiếng Việt và hàm định dạng số liệu khớp 100%
 * với docs/03-api/metrics-definition.md (Mục 5.4 và Mục 8).
 */
import type {
  AssessmentStatus,
  AssessmentType,
  DeltaPct,
  Label,
  PercentOrNull,
  ReasonCode,
  RecommendationEmptyReason,
  TrendStatus,
  WeekState,
} from '../types';

export const LABEL_TEXT: Record<Label, string> = {
  strong: 'Mạnh',
  medium: 'Trung bình',
  weak: 'Yếu',
  insufficient: 'Chưa đủ dữ liệu',
  no_data: 'Chưa có dữ liệu',
};

export const LABEL_SYMBOL: Record<Label, string> = {
  strong: '✓',
  medium: '~',
  weak: '!',
  insufficient: '◌',
  no_data: '—',
};

export const TREND_TEXT: Record<TrendStatus, string> = {
  up: 'Tăng',
  down: 'Giảm',
  stable: 'Ổn định',
  insufficient: 'Chưa đủ dữ liệu',
};

export const TREND_SYMBOL: Record<TrendStatus, string> = {
  up: '↑',
  down: '↓',
  stable: '→',
  insufficient: '◌',
};

export const WEEK_STATE_TEXT: Record<WeekState, string> = {
  past: 'Đã qua',
  current: 'Tuần này',
  future: 'Sắp tới',
};

export const ASSESSMENT_STATUS_TEXT: Record<AssessmentStatus, string> = {
  not_assigned: 'Chưa giao',
  not_done: 'Chưa làm',
  done: 'Đã làm',
};

export const ASSESSMENT_TYPE_TEXT: Record<AssessmentType, string> = {
  exercise: 'Bài tập',
  quiz: 'Quiz',
  exam: 'Kiểm tra',
};

export const REASON_CODE_TEXT: Record<ReasonCode, string> = {
  low_average: 'Điểm trung bình thấp',
  many_wrong_answers: 'Tỷ lệ câu sai cao',
  declining_trend: 'Xu hướng giảm',
};

export const EMPTY_REASON_TEXT: Record<Exclude<RecommendationEmptyReason, null>, string> = {
  no_topic_needs_review: 'Hiện chưa có chủ đề nào cần ôn gấp. Hãy tiếp tục duy trì!',
  insufficient_data: 'Chưa đủ dữ liệu để gợi ý. Hãy làm thêm bài tập.',
};

export const SYNTHETIC_DATA_LABEL = 'Dữ liệu thử nghiệm';

/**
 * Định dạng số theo chuẩn tiếng Việt (dấu phẩy thập phân, bỏ ",0" thừa).
 * Ví dụ: 45.0 -> "45", 78.3 -> "78,3", 0 -> "0".
 */
export function formatNumberVi(value: number): string {
  const fixed = value.toFixed(1);
  const trimmed = fixed.endsWith('.0') ? fixed.slice(0, -2) : fixed;
  return trimmed.replace('.', ',');
}

/**
 * Định dạng điểm phần trăm. Phân biệt tuyệt đối giữa null ("Chưa có dữ liệu") và 0 ("0%") (NFR04).
 */
export function formatPercent(value: PercentOrNull, emptyText = 'Chưa có dữ liệu'): string {
  if (value === null) {
    return emptyText;
  }
  return `${formatNumberVi(value)}%`;
}

/**
 * Định dạng chênh lệch điểm phần trăm (có dấu + / −).
 */
export function formatDeltaPct(delta: DeltaPct): string {
  if (delta === null) {
    return '—';
  }
  if (delta > 0) {
    return `+${formatNumberVi(delta)} điểm %`;
  }
  if (delta < 0) {
    return `−${formatNumberVi(Math.abs(delta))} điểm %`;
  }
  return '0 điểm %';
}

/**
 * Định dạng thời gian học từ phút sang giờ/phút tiếng Việt.
 */
export function formatStudyMinutes(totalMinutes: number): string {
  const safe = Math.max(0, Math.round(totalMinutes));
  const hours = Math.floor(safe / 60);
  const minutes = safe % 60;

  if (hours === 0) {
    return `${minutes} phút`;
  }
  if (minutes === 0) {
    return `${hours} giờ`;
  }
  return `${hours} giờ ${minutes} phút`;
}

/** Định dạng thời lượng làm bài từ giây sang phút/giây tiếng Việt. */
export function formatDurationSeconds(seconds: number | null): string {
  if (seconds === null) {
    return '—';
  }
  const safe = Math.max(0, Math.round(seconds));
  if (safe < 60) {
    return `${safe} giây`;
  }
  const minutes = Math.round(safe / 60);
  return `${minutes} phút`;
}

/** Định dạng mốc thời gian ISO 8601 sang chuỗi ngắn gọn dễ đọc. */
export function formatDateTimeVi(iso: string | null): string {
  if (!iso) {
    return '—';
  }
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  const day = String(date.getDate()).padStart(2, '0');
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const year = date.getFullYear();
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  return `${day}/${month}/${year} ${hours}:${minutes}`;
}
