import { Link } from 'react-router-dom';
import styles from '../components/layout/AppLayout.module.css';

/** Trang 1: Đăng nhập hệ thống (FR01, NFR06). */
export function LoginPage() {
  return (
    <div style={{ maxWidth: 440, margin: '80px auto', padding: '0 16px' }}>
      <section className={styles.pageCard}>
        <h1>Đăng nhập StudyLens</h1>
        <p className={styles.muted}>
          Khung trang đăng nhập (W1-A3). Giao diện biểu mẫu và xác thực JWT sẽ được hoàn thiện ở
          tuần 2.
        </p>
        <Link to="/" className={styles.footerLink}>
          Vào Dashboard tổng quan →
        </Link>
      </section>
    </div>
  );
}
