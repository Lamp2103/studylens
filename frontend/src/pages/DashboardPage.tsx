import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getDashboardSummary, getRecommendations, getTopics, queryKeys } from '../api';
import { TopicScoreBarChart } from '../components/charts/TopicScoreBarChart';
import { DataSourceTag, QueryStateBoundary, TrendBadge } from '../components/common';
import { KpiCard } from '../components/dashboard/KpiCard';
import { StrengthsWeaknessesPanel } from '../components/dashboard/StrengthsWeaknessesPanel';
import { TopRecommendationPreview } from '../components/recommendation/TopRecommendationPreview';
import { formatPercent, formatStudyMinutes } from '../utils';
import styles from './DashboardPage.module.css';

/** Trang 2: Dashboard tổng quan (FR02, FR04, FR05, FR09, NFR04, NFR07, NFR11). */
export function DashboardPage() {
  const summaryQuery = useQuery({
    queryKey: queryKeys.dashboardSummary,
    queryFn: getDashboardSummary,
  });

  const topicsQuery = useQuery({
    queryKey: queryKeys.topics,
    queryFn: getTopics,
  });

  const recsQuery = useQuery({
    queryKey: queryKeys.recommendations,
    queryFn: getRecommendations,
  });

  const summary = summaryQuery.data;

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div className={styles.titleGroup}>
          <h1 className={styles.title}>Dashboard tổng quan</h1>
          <p className={styles.subtitle}>
            {summary
              ? `${summary.course.code} – ${summary.course.name} · Tuần ${summary.current_week}/${summary.total_weeks}`
              : 'Tổng hợp điểm trung bình, tiến độ hoàn thành, xu hướng và phân tích theo chủ đề'}
          </p>
        </div>

        <div className={styles.actions}>
          {summary?.is_synthetic && <DataSourceTag />}
          <Link to="/topics" className={styles.primaryLink}>
            + Nhập kết quả mới
          </Link>
        </div>
      </header>

      <QueryStateBoundary query={summaryQuery} loadingVariant="card" loadingCount={4}>
        {(data) => {
          const trendSubtext =
            data.trend.latest_week !== null && data.trend.previous_week !== null
              ? `Tuần ${data.trend.latest_week} so với tuần ${data.trend.previous_week}`
              : 'Cần ít nhất 2 tuần có dữ liệu';

          return (
            <section className={styles.kpiGrid} aria-label="Các chỉ số học tập chính">
              <KpiCard
                title="Điểm trung bình"
                value={formatPercent(data.average_pct)}
                subtext="Tính theo lần làm gần nhất của các bài đã làm"
              />
              <KpiCard
                title="Tiến độ hoàn thành"
                value={`${data.completion.done} / ${data.completion.assigned} bài`}
                subtext={`${formatPercent(data.completion.pct)} bài đã giao đến tuần ${data.current_week}`}
              />
              <KpiCard
                title="Xu hướng tuần gần nhất"
                value={<TrendBadge status={data.trend.status} deltaPct={data.trend.delta_pct} />}
                subtext={trendSubtext}
              />
              <KpiCard
                title="Thời gian học"
                value={formatStudyMinutes(data.study_time.total_minutes)}
                subtext={`Tuần này: ${formatStudyMinutes(data.study_time.current_week_minutes)}`}
                badge={data.is_synthetic ? <DataSourceTag /> : undefined}
              />
            </section>
          );
        }}
      </QueryStateBoundary>

      <div className={styles.mainGrid}>
        <QueryStateBoundary
          query={topicsQuery}
          loadingVariant="chart"
          loadingCount={1}
          isEmpty={(res) => res.items.length === 0}
          emptyProps={{
            title: 'Chưa có chủ đề nào',
            description: 'Môn học hiện chưa có danh sách chủ đề để hiển thị.',
          }}
        >
          {(topicData) => <TopicScoreBarChart topics={topicData.items} />}
        </QueryStateBoundary>

        <div className={styles.sideColumn}>
          {summary && topicsQuery.data && (
            <StrengthsWeaknessesPanel
              labelCounts={summary.label_counts}
              topics={topicsQuery.data.items}
            />
          )}

          <QueryStateBoundary query={recsQuery} loadingVariant="list" loadingCount={1}>
            {(recData) => <TopRecommendationPreview recommendations={recData} />}
          </QueryStateBoundary>
        </div>
      </div>
    </div>
  );
}
