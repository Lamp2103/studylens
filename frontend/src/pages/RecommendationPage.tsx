import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getRecommendations, queryKeys } from '../api';
import { QueryStateBoundary } from '../components/common';
import { RecommendationCard } from '../components/recommendation/RecommendationCard';
import { RecommendationRuleBanner } from '../components/recommendation/RecommendationRuleBanner';
import { formatDateTimeVi } from '../utils';
import styles from './RecommendationPage.module.css';

/** Trang 5: Gợi ý ôn tập cá nhân hóa nối API thật GET /recommendations (FR05, FR06, NFR05). */
export function RecommendationPage() {
  const recsQuery = useQuery({
    queryKey: queryKeys.recommendations,
    queryFn: ({ signal }) => getRecommendations({ signal }),
  });

  const itemCount = recsQuery.data?.items.length ?? 0;

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div className={styles.titleGroup}>
          <h1 className={styles.title}>Gợi ý ôn tập cá nhân hóa</h1>
          <p className={styles.subtitle}>
            Danh sách chủ đề ưu tiên ôn tập kèm lý do cụ thể và số liệu bằng chứng có thể kiểm
            chứng. Sau khi ôn và nhập kết quả mới ở trang Chi tiết chủ đề, danh sách này sẽ tự động
            được tính lại.
            {recsQuery.data ? ` · Cập nhật: ${formatDateTimeVi(recsQuery.data.as_of)}` : ''}
          </p>
        </div>

        <div className={styles.actions}>
          {recsQuery.data && (
            <span className={styles.countBadge}>Hiển thị {itemCount} / tối đa 5 gợi ý</span>
          )}
          <button
            type="button"
            className={styles.refreshBtn}
            onClick={() => void recsQuery.refetch()}
            disabled={recsQuery.isFetching}
          >
            {recsQuery.isFetching ? 'Đang tải lại...' : 'Làm mới'}
          </button>
        </div>
      </header>

      <RecommendationRuleBanner />

      <QueryStateBoundary
        query={recsQuery}
        loadingVariant="list"
        loadingCount={3}
        isEmpty={(data) => data.items.length === 0}
        emptyProps={(data) => ({
          emptyReason: data.empty_reason,
          action:
            data.empty_reason === 'insufficient_data' ? (
              <Link to="/topics" className={styles.actionLink}>
                Xem danh sách chủ đề →
              </Link>
            ) : undefined,
        })}
      >
        {(data) => {
          const sortedItems = [...data.items].sort((a, b) => a.rank - b.rank);
          return (
            <section className={styles.list} aria-label="Danh sách gợi ý ôn tập">
              {sortedItems.map((item) => (
                <RecommendationCard key={item.id} item={item} />
              ))}
            </section>
          );
        }}
      </QueryStateBoundary>
    </div>
  );
}
