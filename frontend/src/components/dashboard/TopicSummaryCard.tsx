import type { TopicStat } from '../../types';
import { formatPercent } from '../../utils';
import { StatusBadge, TrendBadge } from '../common';
import styles from './TopicSummaryCard.module.css';

export interface TopicSummaryCardProps {
  topic: TopicStat;
  currentWeek: number;
}

/** Thẻ tóm tắt thống kê của chủ đề đang xem (FR03, FR04, NFR04, NFR11). */
export function TopicSummaryCard({ topic, currentWeek }: TopicSummaryCardProps) {
  const wrongDetail =
    topic.total_questions > 0
      ? `${topic.wrong_total}/${topic.total_questions} câu sai`
      : 'Chưa có bài làm';

  const trendSub =
    topic.trend.latest_pct !== null && topic.trend.previous_pct !== null
      ? `Bài gần nhất ${formatPercent(topic.trend.latest_pct)} so với bài trước ${formatPercent(topic.trend.previous_pct)}`
      : 'Cần ít nhất 2 bài đã làm để so sánh';

  return (
    <section className={styles.card} aria-labelledby="topic-summary-heading">
      <div className={styles.topRow}>
        <div className={styles.titleGroup}>
          <div className={styles.headingRow}>
            <h2 id="topic-summary-heading" className={styles.topicTitle}>
              Chủ đề {topic.order_no}: {topic.name}
            </h2>
            <StatusBadge label={topic.label} />
          </div>
          {topic.description && <p className={styles.description}>{topic.description}</p>}
        </div>
      </div>

      <div className={styles.metricsGrid}>
        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Điểm trung bình</span>
          <span className={styles.metricValue}>{formatPercent(topic.avg_pct)}</span>
          <span className={styles.metricSub}>Tính theo lần làm gần nhất</span>
        </div>

        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Tiến độ chủ đề</span>
          <span className={styles.metricValue}>
            {topic.assessments_done} / {topic.assessments_assigned} bài
          </span>
          <span className={styles.metricSub}>Số bài đã giao đến tuần {currentWeek}</span>
        </div>

        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Tỷ lệ câu trả lời sai</span>
          <span className={styles.metricValue}>{formatPercent(topic.wrong_rate_pct)}</span>
          <span className={styles.metricSub}>{wrongDetail}</span>
        </div>

        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Xu hướng chủ đề</span>
          <div className={styles.metricValue}>
            <TrendBadge status={topic.trend.status} deltaPct={topic.trend.delta_pct} />
          </div>
          <span className={styles.metricSub}>{trendSub}</span>
        </div>
      </div>
    </section>
  );
}
