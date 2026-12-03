import { NavLink, Outlet } from 'react-router-dom';
import styles from './AppLayout.module.css';

/** Khung bố cục chung kèm thanh điều hướng 4 trang chính sau đăng nhập. */
export function AppLayout() {
  const navItems = [
    { to: '/', label: 'Dashboard tổng quan', end: true },
    { to: '/topics', label: 'Chi tiết chủ đề', end: false },
    { to: '/progress/weekly', label: 'Tiến bộ theo tuần', end: false },
    { to: '/recommendations', label: 'Gợi ý ôn tập', end: false },
  ];

  return (
    <div className={styles.shell}>
      <aside className={styles.sidebar} aria-label="Điều hướng chính">
        <div>
          <div className={styles.brand}>
            <span className={styles.brandTitle}>StudyLens</span>
            <span className={styles.brandSub}>DEMO101 · CTDL &amp; Giải thuật</span>
          </div>

          <nav className={styles.navList}>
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

        <NavLink to="/login" className={styles.footerLink}>
          Trang đăng nhập
        </NavLink>
      </aside>

      <main className={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}
