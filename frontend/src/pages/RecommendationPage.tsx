import { useQuery } from '@tanstack/react-query';
import { getRecommendations, queryKeys } from '../api';
import { QueryStateBoundary } from '../components/common';
import { RecommendationCard } from '../components/recommendation/RecommendationCard';
import { RecommendationRuleBanner } from '../components/recommendation/RecommendationRuleBanner';
import styles from './RecommendationPage.module.css';

/** Trang 5: Gợi ý ôn tập cá nhân hóa kèm lý do giải thích (FR05, FR06, NFR05). */
export function RecommendationPage() {
  const recsQuery = useQuery({
    queryKey: queryKeys.recommendations,
    queryFn: getRecommendations,
  });

  const itemCount = recsQuery.data?.items.length ?? 0;

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div className={styles.titleGroup}>
          <h1 className={styles.title}>Gợi ý ôn tập cá nhân hóa</h1>
          <p className={styles.subtitle}>
            Danh sách chủ đề ưu tiên ôn tập kèm lý do cụ thể và số liệu bằng chứng có thể kiểm
            chứng.
          </p>
        </div>

        {recsQuery.data && (
          <span className={styles.countBadge}>Hiển thị {itemCount} / tối đa 5 gợi ý</span>
        )}
      </header>

      <RecommendationRuleBanner />

      <QueryStateBoundary
        query={recsQuery}
        loadingVariant="list"
        loadingCount={3}
        isEmpty={(data) => data.items.length === 0}
        emptyProps={(data) => ({ emptyReason: data.empty_reason })}
      >
        {(data) => (
          <section className={styles.list} aria-label="Danh sách gợi ý ôn tập">
            {data.items.map((item) => (
              <RecommendationCard key={item.id} item={item} />
            ))}
          </section>
        )}
      </QueryStateBoundary>
    </div>
  );
}
