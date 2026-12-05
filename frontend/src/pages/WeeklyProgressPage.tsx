import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getWeeklyProgress, queryKeys } from '../api';
import { WeeklyProgressLineChart } from '../components/charts/WeeklyProgressLineChart';
import { QueryStateBoundary, TrendBadge } from '../components/common';
import { KpiCard } from '../components/dashboard/KpiCard';
import { formatPercent, WEEK_STATE_TEXT } from '../utils';
import type { WeekState } from '../types';
import styles from './WeeklyProgressPage.module.css';

const WEEK_STATE_SYMBOL: Record<WeekState, string> = {
  past: '✓',
  current: '●',
  future: '◌',
};

/** Trang 4: Theo dõi tiến bộ theo tuần (FR07, NFR04, NFR11). */
export function WeeklyProgressPage() {
  const weeklyQuery = useQuery({
    queryKey: queryKeys.weeklyProgress,
    queryFn: getWeeklyProgress,
  });

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div className={styles.titleGroup}>
          <h1 className={styles.title}>Tiến bộ theo tuần</h1>
          <p className={styles.subtitle}>
            So sánh điểm trung bình và số bài hoàn thành qua các tuần có dữ liệu.
          </p>
        </div>
      </header>

      <QueryStateBoundary
        query={weeklyQuery}
        loadingVariant="chart"
        loadingCount={2}
        isEmpty={(data) => data.weeks.length === 0}
        emptyProps={{
          title: 'Chưa có dữ liệu theo tuần',
          description: 'Môn học hiện chưa có lịch tuần để thống kê tiến bộ.',
        }}
      >
        {(data) => {
          const latestWeekObj =
            data.trend.latest_week !== null
              ? data.weeks.find((w) => w.week_no === data.trend.latest_week)
              : undefined;
          const prevWeekObj =
            data.trend.previous_week !== null
              ? data.weeks.find((w) => w.week_no === data.trend.previous_week)
              : undefined;

          return (
            <>
              <section className={styles.summaryGrid} aria-label="Tóm tắt xu hướng theo tuần">
                <KpiCard
                  title={
                    latestWeekObj
                      ? `Tuần gần nhất có dữ liệu (Tuần ${latestWeekObj.week_no})`
                      : 'Tuần gần nhất có dữ liệu'
                  }
                  value={formatPercent(latestWeekObj?.avg_pct ?? null)}
                  subtext={
                    latestWeekObj
                      ? `${latestWeekObj.assessments_done} / ${latestWeekObj.assessments_assigned} bài đã làm`
                      : 'Chưa có bài làm nào'
                  }
                />
                <KpiCard
                  title={
                    prevWeekObj
                      ? `Tuần liền trước có dữ liệu (Tuần ${prevWeekObj.week_no})`
                      : 'Tuần liền trước có dữ liệu'
                  }
                  value={formatPercent(prevWeekObj?.avg_pct ?? null)}
                  subtext={
                    prevWeekObj
                      ? `${prevWeekObj.assessments_done} / ${prevWeekObj.assessments_assigned} bài đã làm`
                      : 'Cần ít nhất 2 tuần có dữ liệu'
                  }
                />
                <KpiCard
                  title="Xu hướng giữa 2 tuần gần nhất"
                  value={<TrendBadge status={data.trend.status} deltaPct={data.trend.delta_pct} />}
                  subtext="Ngưỡng thay đổi xu hướng tuần: ±5 điểm %"
                />
              </section>

              <WeeklyProgressLineChart weeks={data.weeks} />

              <section className={styles.tableCard} aria-labelledby="weekly-table-heading">
                <h2 id="weekly-table-heading" className={styles.tableTitle}>
                  Bảng số liệu chi tiết từng tuần
                </h2>

                <div className={styles.tableWrap}>
                  <table className={styles.table} aria-labelledby="weekly-table-heading">
                    <thead>
                      <tr>
                        <th scope="col">Tuần</th>
                        <th scope="col">Trạng thái</th>
                        <th scope="col">Bài đã làm</th>
                        <th scope="col">Điểm trung bình</th>
                        <th scope="col">Chi tiết theo chủ đề</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.weeks.map((week) => (
                        <tr key={week.week_no}>
                          <td>
                            <strong>Tuần {week.week_no}</strong>
                          </td>
                          <td>
                            <span
                              className={`${styles.stateChip} ${styles[week.state]}`}
                              data-week-state={week.state}
                            >
                              <span aria-hidden="true">{WEEK_STATE_SYMBOL[week.state]}</span>
                              <span>{WEEK_STATE_TEXT[week.state]}</span>
                            </span>
                          </td>
                          <td>
                            {week.state === 'future' ? (
                              <span className={styles.muted}>Chưa giao</span>
                            ) : (
                              `${week.assessments_done} / ${week.assessments_assigned}`
                            )}
                          </td>
                          <td>
                            {week.avg_pct !== null ? (
                              <strong>{formatPercent(week.avg_pct)}</strong>
                            ) : (
                              <span className={styles.muted}>Chưa có dữ liệu</span>
                            )}
                          </td>
                          <td>
                            {week.by_topic.length > 0 ? (
                              <div className={styles.topicChips}>
                                {week.by_topic.map((t) => (
                                  <Link
                                    key={t.topic_id}
                                    to={`/topics/${t.topic_id}`}
                                    className={styles.topicChip}
                                  >
                                    <span>{t.name}:</span>
                                    <strong>{formatPercent(t.avg_pct)}</strong>
                                  </Link>
                                ))}
                              </div>
                            ) : (
                              <span className={styles.muted}>—</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            </>
          );
        }}
      </QueryStateBoundary>
    </div>
  );
}
