"""Tầng dịch vụ nghiệp vụ kết nối DB, models và analytics."""

from app.services.learning import (
    get_dashboard_summary,
    get_strengths_weaknesses,
    get_topic_list,
    get_topic_results,
    get_weekly_progress,
    load_student_course_data,
)
from app.services.recommendations import (
    get_recommendations,
    regenerate_recommendations,
)
from app.services.results import create_result

__all__ = [
    "create_result",
    "get_dashboard_summary",
    "get_recommendations",
    "get_strengths_weaknesses",
    "get_topic_list",
    "get_topic_results",
    "get_weekly_progress",
    "load_student_course_data",
    "regenerate_recommendations",
]
