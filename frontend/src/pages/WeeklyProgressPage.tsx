import styles from '../components/layout/AppLayout.module.css';

/** Trang 4: Theo dõi tiến bộ theo tuần (FR07). */
export function WeeklyProgressPage() {
  return (
    <section className={styles.pageCard}>
      <h1>Tiến bộ theo tuần</h1>
      <p className={styles.muted}>
        Biểu đồ đường (Recharts) so sánh điểm trung bình và số bài hoàn thành qua các tuần có dữ
        liệu.
      </p>
    </section>
  );
}
