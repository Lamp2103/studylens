import { Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom';
import { LoadingSkeleton } from './components/common';
import { AppLayout } from './components/layout/AppLayout';
import { useAuth } from './context';
import { DashboardPage } from './pages/DashboardPage';
import { LoginPage } from './pages/LoginPage';
import { RecommendationPage } from './pages/RecommendationPage';
import { TopicDetailPage } from './pages/TopicDetailPage';
import { WeeklyProgressPage } from './pages/WeeklyProgressPage';

/** Bảo vệ các route yêu cầu đăng nhập; chặn truy cập khi chưa đăng nhập hoặc sau khi đăng xuất (FR01, FR12). */
export function ProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div style={{ maxWidth: 960, margin: '48px auto', padding: '0 24px' }}>
        <LoadingSkeleton variant="card" count={3} label="Đang kiểm tra phiên đăng nhập..." />
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return <Outlet />;
}

/** Khai báo định tuyến cho 5 trang chính của StudyLens với bảo vệ xác thực. */
export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/topics" element={<TopicDetailPage />} />
          <Route path="/topics/:topicId" element={<TopicDetailPage />} />
          <Route path="/progress/weekly" element={<WeeklyProgressPage />} />
          <Route path="/recommendations" element={<RecommendationPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
