import { useState, type FormEvent } from 'react';
import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import { AlertBanner, DataSourceTag } from '../components/common';
import { useAuth } from '../context';
import styles from './LoginPage.module.css';

interface LocationState {
  from?: { pathname?: string };
}

/** Trang 1: Đăng nhập hệ thống (FR01, NFR06, NFR07). */
export function LoginPage() {
  const { isAuthenticated, isLoading, signIn } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const state = location.state as LocationState | null;
  const redirectTo =
    state?.from?.pathname && state.from.pathname !== '/login' ? state.from.pathname : '/';

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<unknown>(null);
  const [validationMessage, setValidationMessage] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (!isLoading && isAuthenticated) {
    return <Navigate to={redirectTo} replace />;
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setValidationMessage(null);

    const trimmedUser = username.trim();
    if (!trimmedUser || !password) {
      setValidationMessage('Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.');
      return;
    }

    setSubmitting(true);
    try {
      await signIn({ username: trimmedUser, password });
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(err);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className={styles.wrapper}>
      <section className={styles.card} aria-labelledby="login-heading">
        <header className={styles.header}>
          <span className={styles.brand}>StudyLens</span>
          <h1 id="login-heading" className={styles.title}>
            Đăng nhập StudyLens
          </h1>
          <p className={styles.subtitle}>
            Phân tích kết quả học tập &amp; gợi ý ôn tập có giải thích
          </p>
        </header>

        {validationMessage && <AlertBanner variant="error" message={validationMessage} />}
        {error !== null && <AlertBanner variant="error" error={error} />}

        <form className={styles.form} onSubmit={(e) => void handleSubmit(e)} noValidate>
          <div className={styles.field}>
            <label htmlFor="login-username" className={styles.label}>
              Tên đăng nhập
            </label>
            <input
              id="login-username"
              name="username"
              type="text"
              autoComplete="username"
              placeholder="Ví dụ: sv02"
              className={styles.input}
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              disabled={submitting}
              aria-required="true"
              aria-invalid={Boolean(validationMessage && !username.trim())}
            />
          </div>

          <div className={styles.field}>
            <label htmlFor="login-password" className={styles.label}>
              Mật khẩu
            </label>
            <input
              id="login-password"
              name="password"
              type="password"
              autoComplete="current-password"
              placeholder="Nhập mật khẩu"
              className={styles.input}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              disabled={submitting}
              aria-required="true"
              aria-invalid={Boolean(validationMessage && !password)}
            />
          </div>

          <button type="submit" className={styles.submitBtn} disabled={submitting}>
            {submitting ? 'Đang đăng nhập...' : 'Đăng nhập'}
          </button>
        </form>

        <div className={styles.demoBox}>
          <div>
            <DataSourceTag />
          </div>
          <span>
            Tài khoản sinh viên mô phỏng: <strong>sv01</strong> – <strong>sv05</strong> · Mật khẩu:{' '}
            <strong>Demo@123</strong>
          </span>
        </div>
      </section>
    </div>
  );
}
