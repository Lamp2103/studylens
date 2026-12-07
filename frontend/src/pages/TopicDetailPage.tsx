import { useQuery } from '@tanstack/react-query';
import { Link, useParams } from 'react-router-dom';
import { getTopicResults, getTopics, queryKeys } from '../api';
import { AlertBanner, QueryStateBoundary } from '../components/common';
import { AssessmentHistoryTable } from '../components/dashboard/AssessmentHistoryTable';
import { ResultEntryForm } from '../components/dashboard/ResultEntryForm';
import { TopicSelectorTabs } from '../components/dashboard/TopicSelectorTabs';
import { TopicSummaryCard } from '../components/dashboard/TopicSummaryCard';
import { PageHeader } from '../components/layout/PageHeader';
import styles from './TopicDetailPage.module.css';

function parseTopicId(raw?: string): number | null {
  if (!raw) return null;
  const parsed = Number(raw);
  return Number.isInteger(parsed) && parsed >= 1 ? parsed : Number.NaN;
}

/** Trang 3: Chi tiết kết quả theo chủ đề, danh sách bài và lịch sử làm bài (FR03, FR04). */
export function TopicDetailPage() {
  const { topicId } = useParams();
  const parsedParam = parseTopicId(topicId);
  const isInvalidParam = parsedParam !== null && Number.isNaN(parsedParam);

  const topicsQuery = useQuery({
    queryKey: queryKeys.topics,
    queryFn: getTopics,
  });

  const activeTopicId =
    parsedParam !== null && !Number.isNaN(parsedParam)
      ? parsedParam
      : (topicsQuery.data?.items[0]?.id ?? null);

  const resultsQuery = useQuery({
    queryKey: queryKeys.topicResults(activeTopicId ?? 0),
    queryFn: () => getTopicResults(activeTopicId!),
    enabled: activeTopicId !== null && !isInvalidParam,
  });

  const activeTopicName =
    resultsQuery.data?.topic.name ??
    topicsQuery.data?.items.find((t) => t.id === activeTopicId)?.name;

  return (
    <div className={styles.page}>
      <PageHeader
        title={activeTopicName ? `Chi tiết chủ đề: ${activeTopicName}` : 'Chi tiết chủ đề'}
        subtitle="Xem thống kê chủ đề, danh sách bài đánh giá, trạng thái giao bài và lịch sử từng lần làm."
        actions={
          <Link to="/" className={styles.backLink}>
            ← Về Dashboard
          </Link>
        }
      />

      <QueryStateBoundary
        query={topicsQuery}
        loadingVariant="list"
        loadingCount={1}
        isEmpty={(res) => res.items.length === 0}
        emptyProps={{
          title: 'Chưa có chủ đề nào',
          description: 'Môn học hiện chưa có danh sách chủ đề để hiển thị.',
        }}
      >
        {(topicList) => (
          <TopicSelectorTabs
            topics={topicList.items}
            activeTopicId={activeTopicId ?? topicList.items[0].id}
          />
        )}
      </QueryStateBoundary>

      {isInvalidParam ? (
        <AlertBanner
          variant="error"
          message={`Mã chủ đề "${topicId}" không hợp lệ. Vui lòng chọn một chủ đề từ danh sách phía trên.`}
        />
      ) : activeTopicId !== null ? (
        <QueryStateBoundary query={resultsQuery} loadingVariant="table" loadingCount={4}>
          {(detail) => (
            <>
              <TopicSummaryCard topic={detail.topic} currentWeek={detail.current_week} />
              <div className={styles.contentGrid}>
                <AssessmentHistoryTable assessments={detail.assessments} />
                <ResultEntryForm topicId={detail.topic.id} assessments={detail.assessments} />
              </div>
            </>
          )}
        </QueryStateBoundary>
      ) : null}
    </div>
  );
}
