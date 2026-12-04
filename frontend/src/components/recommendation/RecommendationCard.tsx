import { Link } from 'react-router-dom';
import type { Recommendation } from '../../types';
import { formatNumberVi, formatPercent } from '../../utils';
import { TrendBadge } from '../common';
import { ReasonChip } from './ReasonChip';
import styles from './RecommendationCard.module.css';

export interface RecommendationCardProps {
  item: Recommendation;
}

/**
 * Thẻ gợi ý ôn tập cá nhân hóa kèm lý do giải thích từng dòng và số liệu bằng chứng (FR05, FR06, NFR05).
 */
export function RecommendationCard({ item }: RecommendationCardProps) {
  const cardClass = item.rank === 1 ? `${styles.card} ${styles.topPriority}` : styles.card;
  const { metrics } = item;

  return (
    <article className={cardClass} aria-labelledby={`rec-topic-${item.id}`}>
      <div className={styles.header}>
        <div className={styles.titleGroup}>
          <span className={styles.rankBadge}>Ưu tiên #{item.rank}</span>
          <h2 id={`rec-topic-${item.id}`} className={styles.topicTitle}>
            {item.topic.name}
          </h2>
        </div>

        <div className={styles.rightGroup}>
          <span className={styles.priorityScore}>
            Điểm ưu tiên: {formatNumberVi(item.priority_score)} / 100
          </span>
          <Link to={`/topics/${item.topic.id}`} className={styles.detailLink}>
            Xem chi tiết chủ đề →
          </Link>
        </div>
      </div>

      <div className={styles.reasonsSection}>
        <span className={styles.sectionLabel}>Lý do hệ thống đề xuất ôn tập (FR06):</span>
        <ul className={styles.reasonList}>
          {item.reasons.map((reason) => (
            <li key={`${item.id}-${reason.code}`} className={styles.reasonItem}>
              <ReasonChip code={reason.code} />
              <span>{reason.detail}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className={styles.metricsBar} aria-label="Số liệu bằng chứng kiểm chứng">
        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Điểm trung bình chủ đề</span>
          <span className={styles.metricValue}>{formatPercent(metrics.avg_pct)}</span>
        </div>

        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Số bài đã làm</span>
          <span className={styles.metricValue}>{metrics.done} bài</span>
        </div>

        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Tỷ lệ câu trả lời sai</span>
          <span className={styles.metricValue}>
            {formatPercent(metrics.wrong_rate_pct)} ({metrics.wrong_total}/{metrics.total_questions}{' '}
            câu)
          </span>
        </div>

        <div className={styles.metricItem}>
          <span className={styles.metricLabel}>Xu hướng chủ đề</span>
          <div>
            <TrendBadge status={metrics.trend.status} deltaPct={metrics.trend.delta_pct} />
          </div>
        </div>
      </div>
    </article>
  );
}
