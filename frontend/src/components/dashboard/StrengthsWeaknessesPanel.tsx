import { Link } from 'react-router-dom';
import type { LabelCounts, TopicStat } from '../../types';
import { formatPercent } from '../../utils';
import { StatusBadge } from '../common';
import styles from './StrengthsWeaknessesPanel.module.css';

export interface StrengthsWeaknessesPanelProps {
  labelCounts: LabelCounts;
  topics: TopicStat[];
}

/** Khối tóm tắt Điểm mạnh / Cần cải thiện trên Dashboard (FR04, NFR11). */
export function StrengthsWeaknessesPanel({ labelCounts, topics }: StrengthsWeaknessesPanelProps) {
  const strongTopics = topics.filter((t) => t.label === 'strong');
  const weakTopics = topics.filter((t) => t.label === 'weak');

  return (
    <section className={styles.panel} aria-labelledby="sw-panel-heading">
      <h2 id="sw-panel-heading" className={styles.title}>
        Phân tích Điểm mạnh / Điểm yếu
      </h2>

      <div className={styles.countsRow}>
        <span className={styles.countChip}>Mạnh: {labelCounts.strong}</span>
        <span className={styles.countChip}>Trung bình: {labelCounts.medium}</span>
        <span className={styles.countChip}>Yếu: {labelCounts.weak}</span>
        {labelCounts.insufficient > 0 && (
          <span className={styles.countChip}>Chưa đủ dữ liệu: {labelCounts.insufficient}</span>
        )}
        {labelCounts.no_data > 0 && (
          <span className={styles.countChip}>Chưa có dữ liệu: {labelCounts.no_data}</span>
        )}
      </div>

      <div className={styles.group}>
        <span className={styles.groupTitle}>✓ Điểm mạnh (≥ 75%)</span>
        {strongTopics.length > 0 ? (
          <ul className={styles.list}>
            {strongTopics.map((t) => (
              <li key={t.id}>
                <Link to={`/topics/${t.id}`} className={styles.itemLink}>
                  <span>{t.name}</span>
                  <span>
                    <strong>{formatPercent(t.avg_pct)}</strong> <StatusBadge label={t.label} />
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p className={styles.muted}>Chưa có chủ đề nào đạt mức Mạnh.</p>
        )}
      </div>

      <div className={styles.group}>
        <span className={styles.groupTitle}>! Cần cải thiện (&lt; 50%)</span>
        {weakTopics.length > 0 ? (
          <ul className={styles.list}>
            {weakTopics.map((t) => (
              <li key={t.id}>
                <Link to={`/topics/${t.id}`} className={styles.itemLink}>
                  <span>{t.name}</span>
                  <span>
                    <strong>{formatPercent(t.avg_pct)}</strong> <StatusBadge label={t.label} />
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p className={styles.muted}>Hiện không có chủ đề nào ở mức Yếu.</p>
        )}
      </div>
    </section>
  );
}
