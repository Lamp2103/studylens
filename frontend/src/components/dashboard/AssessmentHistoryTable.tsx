import type { AssessmentProgress, AssessmentStatus } from '../../types';
import {
  ASSESSMENT_STATUS_TEXT,
  ASSESSMENT_TYPE_TEXT,
  formatDateTimeVi,
  formatDurationSeconds,
  formatNumberVi,
  formatPercent,
} from '../../utils';
import { EmptyState } from '../common';
import styles from './AssessmentHistoryTable.module.css';

export interface AssessmentHistoryTableProps {
  assessments: AssessmentProgress[];
}

const STATUS_SYMBOL: Record<AssessmentStatus, string> = {
  done: '✓',
  not_done: '○',
  not_assigned: '—',
};

/**
 * Bảng danh sách bài đánh giá và lịch sử tất cả các lần làm bài theo chủ đề (FR03, NFR04, NFR11).
 * Bài chưa giao (status = not_assigned) hiển thị rõ nhãn "Chưa giao", không hiển thị điểm 0%.
 */
export function AssessmentHistoryTable({ assessments }: AssessmentHistoryTableProps) {
  if (assessments.length === 0) {
    return (
      <EmptyState
        title="Chưa có bài đánh giá"
        description="Chủ đề này hiện chưa có bài tập hoặc bài kiểm tra nào."
      />
    );
  }

  return (
    <section className={styles.card} aria-labelledby="assessment-history-heading">
      <div className={styles.header}>
        <h2 id="assessment-history-heading" className={styles.title}>
          Danh sách bài đánh giá &amp; Lịch sử làm bài
        </h2>
        <p className={styles.subtitle}>
          Quy tắc tính điểm: Khi làm lại bài nhiều lần, chỉ lần làm gần nhất (attempt_no lớn nhất)
          được tính vào điểm trung bình và xu hướng.
        </p>
      </div>

      <div className={styles.tableWrap}>
        <table className={styles.table} aria-labelledby="assessment-history-heading">
          <thead>
            <tr>
              <th scope="col">Bài đánh giá</th>
              <th scope="col">Tuần</th>
              <th scope="col">Trạng thái</th>
              <th scope="col">Lần gần nhất (tính điểm)</th>
              <th scope="col">Lịch sử các lần làm</th>
            </tr>
          </thead>
          <tbody>
            {assessments.map((item) => (
              <tr key={item.assessment_id}>
                <td>
                  <div className={styles.assessmentTitle}>{item.title}</div>
                  <div className={styles.meta}>
                    {ASSESSMENT_TYPE_TEXT[item.type]} · {item.total_questions} câu · Thang{' '}
                    {formatNumberVi(item.max_score)} điểm
                    {item.due_date ? ` · Hạn: ${item.due_date}` : ''}
                  </div>
                </td>
                <td>Tuần {item.week_no}</td>
                <td>
                  <span
                    className={`${styles.statusChip} ${styles[item.status]}`}
                    data-assessment-status={item.status}
                  >
                    <span aria-hidden="true">{STATUS_SYMBOL[item.status]}</span>
                    <span>{ASSESSMENT_STATUS_TEXT[item.status]}</span>
                  </span>
                </td>
                <td>
                  {item.latest ? (
                    <div>
                      <strong>{formatPercent(item.latest.pct)}</strong>{' '}
                      <span className={styles.muted}>
                        ({formatNumberVi(item.latest.score)}/{formatNumberVi(item.max_score)})
                      </span>
                      <div className={styles.meta}>
                        Sai {item.latest.wrong_count}/{item.total_questions} câu
                      </div>
                    </div>
                  ) : (
                    <span className={styles.muted}>—</span>
                  )}
                </td>
                <td>
                  {item.attempts.length > 0 ? (
                    <ul className={styles.attemptList}>
                      {item.attempts.map((attempt) => {
                        const isLatest = item.latest?.attempt_no === attempt.attempt_no;
                        return (
                          <li key={attempt.id} className={styles.attemptRow}>
                            <strong>Lần {attempt.attempt_no}:</strong>
                            <span>
                              {formatPercent(attempt.pct)} ({formatNumberVi(attempt.score)}/
                              {formatNumberVi(item.max_score)})
                            </span>
                            <span className={styles.muted}>· Sai {attempt.wrong_count} câu</span>
                            <span className={styles.muted}>
                              · {formatDurationSeconds(attempt.duration_seconds)}
                            </span>
                            <span className={styles.muted}>
                              · {formatDateTimeVi(attempt.completed_at)}
                            </span>
                            {isLatest && <span className={styles.latestTag}>● Lần gần nhất</span>}
                          </li>
                        );
                      })}
                    </ul>
                  ) : (
                    <span className={styles.muted}>
                      {item.status === 'not_assigned' ? 'Chưa giao' : 'Chưa có lần làm nào'}
                    </span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
