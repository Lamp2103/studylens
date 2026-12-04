import { Link } from 'react-router-dom';
import type { RecommendationList } from '../../types';
import { formatNumberVi } from '../../utils';
import { EmptyState } from '../common';
import styles from './TopRecommendationPreview.module.css';

export interface TopRecommendationPreviewProps {
  recommendations: RecommendationList;
}

/** Thẻ xem trước gợi ý ôn tập ưu tiên #1 trên Dashboard (FR05, FR06, NFR05). */
export function TopRecommendationPreview({ recommendations }: TopRecommendationPreviewProps) {
  const top = recommendations.items[0];

  if (!top) {
    return <EmptyState emptyReason={recommendations.empty_reason} />;
  }

  return (
    <section className={styles.card} aria-labelledby="top-rec-heading">
      <div className={styles.header}>
        <h2 id="top-rec-heading" className={styles.title}>
          Gợi ý ôn tập ưu tiên #{top.rank}
        </h2>
        <span className={styles.priority}>Ưu tiên: {formatNumberVi(top.priority_score)} / 100</span>
      </div>

      <div className={styles.topicTitle}>{top.topic.name}</div>
      <p className={styles.reason}>{top.reason_text}</p>

      <Link to="/recommendations" className={styles.cta}>
        Xem tất cả {recommendations.items.length} gợi ý &amp; giải thích →
      </Link>
    </section>
  );
}
