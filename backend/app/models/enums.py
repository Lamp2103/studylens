"""Các tập giá trị cố định. Là nguồn duy nhất cho cả CHECK trong DB lẫn schema Pydantic sau này."""

from enum import StrEnum


class Role(StrEnum):
    STUDENT = "student"
    ADMIN = "admin"


class AssessmentType(StrEnum):
    EXERCISE = "exercise"
    QUIZ = "quiz"
    EXAM = "exam"


class SessionSource(StrEnum):
    SEED = "seed"
    MANUAL = "manual"
    TIMER = "timer"


class RecommendationType(StrEnum):
    REVIEW_TOPIC = "review_topic"
    RETRY_ASSESSMENT = "retry_assessment"
    PRACTICE_MORE = "practice_more"


class RecommendationStatus(StrEnum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DISMISSED = "dismissed"
    COMPLETED = "completed"


class Label(StrEnum):
    STRONG = "strong"
    MEDIUM = "medium"
    WEAK = "weak"
    INSUFFICIENT = "insufficient"
    NO_DATA = "no_data"


class TrendStatus(StrEnum):
    UP = "up"
    DOWN = "down"
    STABLE = "stable"
    INSUFFICIENT = "insufficient"


class ReasonCode(StrEnum):
    LOW_AVERAGE = "low_average"
    MANY_WRONG_ANSWERS = "many_wrong_answers"
    DECLINING_TREND = "declining_trend"


class AssessmentStatus(StrEnum):
    NOT_ASSIGNED = "not_assigned"
    NOT_DONE = "not_done"
    DONE = "done"


class WeekState(StrEnum):
    PAST = "past"
    CURRENT = "current"
    FUTURE = "future"


class EmptyReason(StrEnum):
    NO_TOPIC_NEEDS_REVIEW = "no_topic_needs_review"
    INSUFFICIENT_DATA = "insufficient_data"


class ErrorCode(StrEnum):
    INVALID_CREDENTIALS = "invalid_credentials"
    UNAUTHORIZED = "unauthorized"
    NOT_FOUND = "not_found"
    VALIDATION_ERROR = "validation_error"
    ASSESSMENT_NOT_ASSIGNED = "assessment_not_assigned"
    INTERNAL_ERROR = "internal_error"
