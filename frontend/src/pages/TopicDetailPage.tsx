import { useParams } from 'react-router-dom';
import styles from '../components/layout/AppLayout.module.css';

/** Trang 3: Chi tiết kết quả theo chủ đề và cập nhật kết quả mới (FR03, FR08). */
export function TopicDetailPage() {
  const { topicId } = useParams();

  return (
    <section className={styles.pageCard}>
      <h1>Chi tiết chủ đề{topicId ? ` #${topicId}` : ''}</h1>
      <p className={styles.muted}>
        Hiển thị điểm trung bình, tỷ lệ câu sai, lịch sử các lần làm bài theo chủ đề và biểu mẫu cập
        nhật kết quả mới.
      </p>
    </section>
  );
}
