import styles from '../components/layout/AppLayout.module.css';

/** Trang 5: Gợi ý ôn tập cá nhân hóa kèm lý do giải thích (FR05, FR06, NFR05). */
export function RecommendationPage() {
  return (
    <section className={styles.pageCard}>
      <h1>Gợi ý ôn tập cá nhân hóa</h1>
      <p className={styles.muted}>
        Danh sách chủ đề cần ưu tiên ôn tập kèm lý do giải thích và số liệu bằng chứng có thể kiểm
        chứng.
      </p>
    </section>
  );
}
