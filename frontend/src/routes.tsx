import { Navigate, Route, Routes } from 'react-router-dom';
import { AppLayout } from './components/layout/AppLayout';
import { DashboardPage } from './pages/DashboardPage';
import { LoginPage } from './pages/LoginPage';
import { RecommendationPage } from './pages/RecommendationPage';
import { TopicDetailPage } from './pages/TopicDetailPage';
import { WeeklyProgressPage } from './pages/WeeklyProgressPage';

/** Khai báo định tuyến cơ bản cho 5 trang chính của StudyLens. */
export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<AppLayout />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/topics" element={<TopicDetailPage />} />
        <Route path="/topics/:topicId" element={<TopicDetailPage />} />
        <Route path="/progress/weekly" element={<WeeklyProgressPage />} />
        <Route path="/recommendations" element={<RecommendationPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
