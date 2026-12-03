/**
 * Kiểu dữ liệu TypeScript đồng bộ 100% với docs/03-api/openapi.yaml.
 * Giữ nguyên tên trường snake_case theo đúng payload JSON từ Backend.
 */

// ------------------------------------------------------------------ Kiểu cơ bản & Enum

/** Thời điểm ISO 8601 UTC (ví dụ: 2026-11-12T11:00:00.000Z). */
export type Timestamp = string;

/** Ngày YYYY-MM-DD (ví dụ: 2026-10-12). */
export type DateString = string;

/** Phần trăm 0..100, làm tròn 1 chữ số thập phân (ROUND_HALF_UP). */
export type Percent = number;

/** Phần trăm hoặc null khi chưa có dữ liệu (null KHÔNG phải 0). */
export type PercentOrNull = number | null;

/** Chênh lệch điểm phần trăm (-100..100) hoặc null khi chưa đủ dữ liệu. */
export type DeltaPct = number | null;

export type Label = 'strong' | 'medium' | 'weak' | 'insufficient' | 'no_data';

export type TrendStatus = 'up' | 'down' | 'stable' | 'insufficient';

export type AssessmentType = 'exercise' | 'quiz' | 'exam';

export type AssessmentStatus = 'not_assigned' | 'not_done' | 'done';

export type ReasonCode = 'low_average' | 'many_wrong_answers' | 'declining_trend';

export type RecommendationType = 'review_topic' | 'retry_assessment' | 'practice_more';

export type RecommendationStatus = 'pending' | 'accepted' | 'dismissed' | 'completed';

export type RecommendationEmptyReason = 'no_topic_needs_review' | 'insufficient_data' | null;

export type WeekState = 'past' | 'current' | 'future';

export type UserRole = 'student' | 'admin';

export type ErrorCode =
  | 'invalid_credentials'
  | 'unauthorized'
  | 'not_found'
  | 'validation_error'
  | 'assessment_not_assigned'
  | 'internal_error';

// ------------------------------------------------------------------ Lỗi & Hệ thống

export interface FieldError {
  field: string;
  message: string;
}

export interface ApiErrorBody {
  code: ErrorCode;
  message: string;
  fields?: FieldError[];
}

export interface ErrorResponse {
  error: ApiErrorBody;
}

export interface HealthResponse {
  status: 'ok' | 'degraded';
  database: 'ok' | 'error';
  app: string;
  version: string;
  environment: string;
  time: string;
}

// ------------------------------------------------------------------ Xác thực (FR01, FR12)

export interface User {
  id: number;
  username: string;
  display_name: string;
  role: UserRole;
  is_synthetic: boolean;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: 'bearer';
  expires_in: number;
  user: User;
}

// ------------------------------------------------------------------ Thành phần dùng chung

export interface CourseRef {
  id: number;
  code: string;
  name: string;
}

export interface TopicRef {
  id: number;
  name: string;
}

export interface Trend {
  status: TrendStatus;
  delta_pct: DeltaPct;
  latest_week: number | null;
  previous_week: number | null;
}

export interface TopicTrend {
  status: TrendStatus;
  delta_pct: DeltaPct;
  latest_pct: PercentOrNull;
  previous_pct: PercentOrNull;
}

export interface Completion {
  done: number;
  assigned: number;
  pct: PercentOrNull;
}

export interface TopicStat {
  id: number;
  name: string;
  order_no: number;
  description: string | null;
  avg_pct: PercentOrNull;
  label: Label;
  assessments_done: number;
  assessments_assigned: number;
  wrong_total: number;
  total_questions: number;
  wrong_rate_pct: PercentOrNull;
  trend: TopicTrend;
}

// ------------------------------------------------------------------ Dashboard (FR02)

export interface StudyTime {
  total_minutes: number;
  current_week_minutes: number;
}

export interface LabelCounts {
  strong: number;
  medium: number;
  weak: number;
  insufficient: number;
  no_data: number;
}

export interface TopicHighlight {
  id: number;
  name: string;
  avg_pct: Percent;
}

export interface DashboardSummary {
  as_of: Timestamp;
  is_synthetic: boolean;
  course: CourseRef;
  current_week: number;
  total_weeks: number;
  average_pct: PercentOrNull;
  completion: Completion;
  trend: Trend;
  study_time: StudyTime;
  label_counts: LabelCounts;
  lowest_topic: TopicHighlight | null;
  highest_topic: TopicHighlight | null;
}

// ------------------------------------------------------------------ Chủ đề (FR03)

export interface TopicList {
  as_of: Timestamp;
  items: TopicStat[];
}

export interface AttemptItem {
  id: number;
  attempt_no: number;
  score: number;
  pct: Percent;
  wrong_count: number;
  started_at: Timestamp | null;
  completed_at: Timestamp;
  duration_seconds: number | null;
}

export interface AssessmentProgress {
  assessment_id: number;
  title: string;
  type: AssessmentType;
  week_no: number;
  total_questions: number;
  max_score: number;
  due_date: DateString | null;
  status: AssessmentStatus;
  latest: AttemptItem | null;
  attempts: AttemptItem[];
}

export interface TopicResults {
  as_of: Timestamp;
  current_week: number;
  topic: TopicStat;
  assessments: AssessmentProgress[];
}

// ------------------------------------------------------------------ Phân tích (FR04)

export interface StrengthsWeaknessesThresholds {
  strong_min_pct: number;
  medium_min_pct: number;
  min_assessments: number;
}

export interface StrengthsWeaknessesGroups {
  strong: TopicStat[];
  medium: TopicStat[];
  weak: TopicStat[];
  insufficient: TopicStat[];
  no_data: TopicStat[];
}

export interface StrengthsWeaknesses {
  as_of: Timestamp;
  thresholds: StrengthsWeaknessesThresholds;
  groups: StrengthsWeaknessesGroups;
}

// ------------------------------------------------------------------ Gợi ý ôn tập (FR05, FR06)

export interface Reason {
  code: ReasonCode;
  detail: string;
}

export interface RecommendationMetrics {
  avg_pct: PercentOrNull;
  done: number;
  wrong_total: number;
  total_questions: number;
  wrong_rate_pct: PercentOrNull;
  trend: TopicTrend;
}

export interface Recommendation {
  id: number;
  rank: number;
  type: RecommendationType;
  topic: TopicRef;
  assessment: { id: number; title: string } | null;
  priority_score: number;
  reason_text: string;
  reasons: Reason[];
  metrics: RecommendationMetrics;
  resource_url: string | null;
  status: RecommendationStatus;
  generated_at: Timestamp;
}

export interface RecommendationList {
  as_of: Timestamp;
  items: Recommendation[];
  empty_reason: RecommendationEmptyReason;
}

// ------------------------------------------------------------------ Tiến bộ theo tuần (FR07)

export interface WeekTopic {
  topic_id: number;
  name: string;
  avg_pct: Percent;
  done: number;
}

export interface WeekProgress {
  week_no: number;
  state: WeekState;
  avg_pct: PercentOrNull;
  assessments_done: number;
  assessments_assigned: number;
  by_topic: WeekTopic[];
}

export interface WeeklyProgress {
  as_of: Timestamp;
  current_week: number;
  total_weeks: number;
  trend: Trend;
  weeks: WeekProgress[];
}

// ------------------------------------------------------------------ Cập nhật kết quả (FR08)

export interface ResultCreate {
  assessment_id: number;
  score: number;
  wrong_count: number;
  started_at?: Timestamp;
  completed_at?: Timestamp;
  duration_seconds?: number;
}

export interface ResultCreatedItem extends AttemptItem {
  assessment_id: number;
  max_score: number;
}

export interface ResultCreated {
  result: ResultCreatedItem;
  recommendations_regenerated: boolean;
}
