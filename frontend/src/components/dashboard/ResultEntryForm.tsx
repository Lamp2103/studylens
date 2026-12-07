import { useEffect, useState, type FormEvent } from 'react';
import { ApiError } from '../../api';
import { useCreateResult } from '../../hooks';
import type { AssessmentProgress, ResultCreated } from '../../types';
import { formatNumberVi, formatPercent } from '../../utils';
import { AlertBanner } from '../common';
import styles from './ResultEntryForm.module.css';

export interface ResultEntryFormProps {
  topicId: number;
  assessments: AssessmentProgress[];
}

interface FormFieldErrors {
  assessment_id?: string;
  score?: string;
  wrong_count?: string;
  duration_seconds?: string;
}

/**
 * Biểu mẫu ghi nhận kết quả bài làm mới (POST /results — FR08, NFR08).
 * - Chỉ cho chọn bài đã giao (not_assigned bị vô hiệu hóa kèm ghi chú).
 * - Kiểm tra dữ liệu phía client trước khi gửi.
 * - Hiển thị lỗi 404, 409, 422 từ server kèm ánh xạ lỗi từng trường.
 * - Tự động làm mới Dashboard, Chủ đề, Tiến bộ tuần và Gợi ý sau khi lưu thành công.
 */
export function ResultEntryForm({ topicId, assessments }: ResultEntryFormProps) {
  const assignedAssessments = assessments.filter((a) => a.status !== 'not_assigned');
  const defaultAssessmentId = assignedAssessments[0]?.assessment_id;

  const [assessmentId, setAssessmentId] = useState<string>(
    defaultAssessmentId !== undefined ? String(defaultAssessmentId) : '',
  );
  const [score, setScore] = useState('');
  const [wrongCount, setWrongCount] = useState('');
  const [durationMinutes, setDurationMinutes] = useState('');
  const [fieldErrors, setFieldErrors] = useState<FormFieldErrors>({});
  const [lastSaved, setLastSaved] = useState<ResultCreated | null>(null);

  useEffect(() => {
    const firstAssigned = assessments.find((a) => a.status !== 'not_assigned');
    setAssessmentId(firstAssigned ? String(firstAssigned.assessment_id) : '');
    setScore('');
    setWrongCount('');
    setDurationMinutes('');
    setFieldErrors({});
    setLastSaved(null);
    // Chỉ reset biểu mẫu và thông báo đã lưu khi người dùng chuyển sang chủ đề khác
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [topicId]);

  useEffect(() => {
    const stillValid = assessments.some(
      (a) => a.status !== 'not_assigned' && String(a.assessment_id) === assessmentId,
    );
    if (!stillValid) {
      const firstAssigned = assessments.find((a) => a.status !== 'not_assigned');
      setAssessmentId(firstAssigned ? String(firstAssigned.assessment_id) : '');
    }
  }, [assessments, assessmentId]);

  const mutation = useCreateResult({
    topicId,
    onSuccess: (data) => {
      setLastSaved(data);
      setScore('');
      setWrongCount('');
      setDurationMinutes('');
      setFieldErrors({});
    },
  });

  const selectedAssessment = assessments.find((a) => String(a.assessment_id) === assessmentId);

  function mapServerFieldErrors(err: unknown): FormFieldErrors {
    if (!(err instanceof ApiError) || !err.fields) {
      return {};
    }
    const mapped: FormFieldErrors = {};
    for (const item of err.fields) {
      if (
        item.field === 'assessment_id' ||
        item.field === 'score' ||
        item.field === 'wrong_count' ||
        item.field === 'duration_seconds'
      ) {
        mapped[item.field] = item.message;
      }
    }
    return mapped;
  }

  function validateClient(): FormFieldErrors {
    const errors: FormFieldErrors = {};

    if (!selectedAssessment) {
      errors.assessment_id = 'Vui lòng chọn một bài đánh giá đã giao.';
    } else if (selectedAssessment.status === 'not_assigned') {
      errors.assessment_id = 'Bài này chưa được giao nên chưa thể nhập kết quả.';
    }

    const trimmedScore = score.trim();
    const numericScore = Number(trimmedScore);
    if (trimmedScore === '' || Number.isNaN(numericScore)) {
      errors.score = 'Vui lòng nhập điểm số hợp lệ.';
    } else if (numericScore < 0) {
      errors.score = 'Điểm số không được âm.';
    } else if (selectedAssessment && numericScore > selectedAssessment.max_score) {
      errors.score = `Điểm số không được vượt quá thang điểm tối đa (${formatNumberVi(selectedAssessment.max_score)}).`;
    }

    const trimmedWrong = wrongCount.trim();
    const numericWrong = Number(trimmedWrong);
    if (trimmedWrong === '' || Number.isNaN(numericWrong) || !Number.isInteger(numericWrong)) {
      errors.wrong_count = 'Vui lòng nhập số câu sai là số nguyên không âm.';
    } else if (numericWrong < 0) {
      errors.wrong_count = 'Số câu sai không được âm.';
    } else if (selectedAssessment && numericWrong > selectedAssessment.total_questions) {
      errors.wrong_count = `Số câu sai không được vượt quá tổng số câu (${selectedAssessment.total_questions}).`;
    }

    const trimmedMinutes = durationMinutes.trim();
    if (trimmedMinutes !== '') {
      const numericMinutes = Number(trimmedMinutes);
      if (Number.isNaN(numericMinutes) || numericMinutes < 0) {
        errors.duration_seconds = 'Thời gian làm bài phải là số không âm.';
      }
    }

    return errors;
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLastSaved(null);
    mutation.reset();

    const clientErrors = validateClient();
    if (Object.keys(clientErrors).length > 0) {
      setFieldErrors(clientErrors);
      return;
    }

    setFieldErrors({});
    const trimmedMinutes = durationMinutes.trim();
    mutation.mutate(
      {
        assessment_id: Number(assessmentId),
        score: Number(score),
        wrong_count: Number(wrongCount),
        ...(trimmedMinutes !== ''
          ? { duration_seconds: Math.round(Number(trimmedMinutes) * 60) }
          : {}),
      },
      {
        onError: (err) => {
          setFieldErrors(mapServerFieldErrors(err));
        },
      },
    );
  }

  const hasAssigned = assignedAssessments.length > 0;

  return (
    <section className={styles.card} aria-labelledby="result-entry-heading">
      <div className={styles.header}>
        <h2 id="result-entry-heading" className={styles.title}>
          Cập nhật kết quả bài làm mới
        </h2>
        <p className={styles.subtitle}>
          Ghi nhận lần làm mới cho bài đã giao. Dashboard, biểu đồ và gợi ý ôn tập sẽ tự động cập
          nhật sau khi lưu.
        </p>
      </div>

      {lastSaved && (
        <AlertBanner
          variant="success"
          message={`Đã lưu lần làm thứ ${lastSaved.result.attempt_no} (${formatPercent(lastSaved.result.pct)}). Dashboard, biểu đồ và gợi ý ôn tập đã được làm mới.`}
        />
      )}

      {mutation.isError && <AlertBanner variant="error" error={mutation.error} />}

      {!hasAssigned ? (
        <AlertBanner
          variant="info"
          message="Chủ đề này hiện chưa có bài đánh giá nào được giao để nhập kết quả."
        />
      ) : (
        <form className={styles.form} onSubmit={handleSubmit} noValidate>
          <div className={styles.field}>
            <label htmlFor="result-assessment" className={styles.label}>
              Chọn bài đánh giá đã giao
            </label>
            <select
              id="result-assessment"
              name="assessment_id"
              className={
                fieldErrors.assessment_id ? `${styles.select} ${styles.inputError}` : styles.select
              }
              value={assessmentId}
              onChange={(e) => {
                setAssessmentId(e.target.value);
                setFieldErrors((prev) => ({ ...prev, assessment_id: undefined }));
              }}
              aria-invalid={Boolean(fieldErrors.assessment_id)}
              aria-describedby={fieldErrors.assessment_id ? 'err-assessment' : undefined}
            >
              {assessments.map((a) => (
                <option
                  key={a.assessment_id}
                  value={a.assessment_id}
                  disabled={a.status === 'not_assigned'}
                >
                  {a.title} (Tuần {a.week_no} · Thang {formatNumberVi(a.max_score)} điểm
                  {a.status === 'not_assigned'
                    ? ' · Chưa giao'
                    : a.status === 'not_done'
                      ? ' · Chưa làm'
                      : ''}
                  )
                </option>
              ))}
            </select>
            {fieldErrors.assessment_id && (
              <span id="err-assessment" className={styles.fieldError} role="alert">
                {fieldErrors.assessment_id}
              </span>
            )}
          </div>

          <div className={styles.field}>
            <label htmlFor="result-score" className={styles.label}>
              Điểm đạt được
              {selectedAssessment ? ` (0 – ${formatNumberVi(selectedAssessment.max_score)})` : ''}
            </label>
            <input
              id="result-score"
              name="score"
              type="number"
              step="0.1"
              min="0"
              max={selectedAssessment?.max_score}
              placeholder={
                selectedAssessment ? `Ví dụ: ${Math.min(7, selectedAssessment.max_score)}` : ''
              }
              className={fieldErrors.score ? `${styles.input} ${styles.inputError}` : styles.input}
              value={score}
              onChange={(e) => {
                setScore(e.target.value);
                setFieldErrors((prev) => ({ ...prev, score: undefined }));
              }}
              aria-invalid={Boolean(fieldErrors.score)}
              aria-describedby={fieldErrors.score ? 'err-score' : undefined}
            />
            {fieldErrors.score && (
              <span id="err-score" className={styles.fieldError} role="alert">
                {fieldErrors.score}
              </span>
            )}
          </div>

          <div className={styles.field}>
            <label htmlFor="result-wrong-count" className={styles.label}>
              Số câu trả lời sai
              {selectedAssessment ? ` (0 – ${selectedAssessment.total_questions})` : ''}
            </label>
            <input
              id="result-wrong-count"
              name="wrong_count"
              type="number"
              step="1"
              min="0"
              max={selectedAssessment?.total_questions}
              placeholder="Ví dụ: 3"
              className={
                fieldErrors.wrong_count ? `${styles.input} ${styles.inputError}` : styles.input
              }
              value={wrongCount}
              onChange={(e) => {
                setWrongCount(e.target.value);
                setFieldErrors((prev) => ({ ...prev, wrong_count: undefined }));
              }}
              aria-invalid={Boolean(fieldErrors.wrong_count)}
              aria-describedby={fieldErrors.wrong_count ? 'err-wrong-count' : undefined}
            />
            {fieldErrors.wrong_count && (
              <span id="err-wrong-count" className={styles.fieldError} role="alert">
                {fieldErrors.wrong_count}
              </span>
            )}
          </div>

          <div className={styles.field}>
            <label htmlFor="result-duration" className={styles.label}>
              Thời gian làm bài (phút — không bắt buộc)
            </label>
            <input
              id="result-duration"
              name="duration_minutes"
              type="number"
              step="1"
              min="0"
              placeholder="Ví dụ: 25"
              className={
                fieldErrors.duration_seconds ? `${styles.input} ${styles.inputError}` : styles.input
              }
              value={durationMinutes}
              onChange={(e) => {
                setDurationMinutes(e.target.value);
                setFieldErrors((prev) => ({ ...prev, duration_seconds: undefined }));
              }}
              aria-invalid={Boolean(fieldErrors.duration_seconds)}
              aria-describedby={fieldErrors.duration_seconds ? 'err-duration' : undefined}
            />
            <span className={styles.hint}>
              Nếu để trống, hệ thống ghi nhận bài làm không kèm thời lượng.
            </span>
            {fieldErrors.duration_seconds && (
              <span id="err-duration" className={styles.fieldError} role="alert">
                {fieldErrors.duration_seconds}
              </span>
            )}
          </div>

          <button type="submit" className={styles.submitBtn} disabled={mutation.isPending}>
            {mutation.isPending ? 'Đang lưu kết quả...' : 'Lưu kết quả & Cập nhật chỉ số'}
          </button>
        </form>
      )}
    </section>
  );
}
