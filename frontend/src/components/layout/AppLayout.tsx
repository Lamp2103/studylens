import { NavLink, Outlet } from 'react-router-dom';
import { useAuth } from '../../context';
import { DataSourceTag } from '../common';
import styles from './AppLayout.module.css';

/** Khung bố cục chung kèm thanh điều hướng 4 trang chính, thông tin người dùng và nút Đăng xuất (FR12). */
export function AppLayout() {
  const { user, signOut } = useAuth();

  const navItems = [
    { to: '/', label: 'Dashboard tổng quan', end: true },
    { to: '/topics', label: 'Chi tiết chủ đề', end: false },
    { to: '/progress/weekly', label: 'Tiến bộ theo tuần', end: false },
    { to: '/recommendations', label: 'Gợi ý ôn tập', end: false },
  ];

  return (
    <div className={styles.shell}>
      <a href="#main-content" className={styles.skipLink}>
        Chuyển tới nội dung chính
      </a>
      <aside className={styles.sidebar} aria-label="Điều hướng chính">
        <div>
          <div className={styles.brand}>
            <span className={styles.brandTitle}>StudyLens</span>
            <span className={styles.brandSub}>DEMO101 · CTDL &amp; Giải thuật</span>
          </div>

          <nav className={styles.navList} aria-label="Menu chức năng">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  isActive ? `${styles.navLink} ${styles.navLinkActive}` : styles.navLink
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>

        <div className={styles.footerBox}>
          {user && (
            <div className={styles.userCard}>
              <span className={styles.userName}>{user.display_name}</span>
              <span className={styles.userMeta}>{user.username}</span>
              {user.is_synthetic && <DataSourceTag />}
            </div>
          )}

          <button type="button" className={styles.logoutBtn} onClick={signOut}>
            Đăng xuất
          </button>
        </div>
      </aside>

      <main id="main-content" tabIndex={-1} className={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}
