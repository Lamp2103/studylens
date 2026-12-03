import styles from '../components/layout/AppLayout.module.css';

/** Trang 2: Dashboard tổng quan (FR02, FR04). */
export function DashboardPage() {
  return (
    <section className={styles.pageCard}>
      <h1>Dashboard tổng quan</h1>
      <p className={styles.muted}>
        Hiển thị điểm trung bình, tiến độ hoàn thành, xu hướng tuần, biểu đồ chủ đề và tóm tắt điểm
        mạnh/điểm yếu.
      </p>
    </section>
  );
}
