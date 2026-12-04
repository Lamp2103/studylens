import { Link } from 'react-router-dom';
import type { TopicStat } from '../../types';
import { formatPercent } from '../../utils';
import { StatusBadge } from '../common';
import styles from './TopicSelectorTabs.module.css';

export interface TopicSelectorTabsProps {
  topics: TopicStat[];
  activeTopicId: number;
}

/** Thanh chọn nhanh các chủ đề trong môn học (FR03, NFR11). */
export function TopicSelectorTabs({ topics, activeTopicId }: TopicSelectorTabsProps) {
  return (
    <nav className={styles.tabs} aria-label="Chọn chủ đề">
      {topics.map((topic) => {
        const isActive = topic.id === activeTopicId;
        return (
          <Link
            key={topic.id}
            to={`/topics/${topic.id}`}
            aria-current={isActive ? 'page' : undefined}
            className={isActive ? `${styles.tab} ${styles.tabActive}` : styles.tab}
          >
            <span>
              {topic.order_no}. {topic.name}
            </span>
            <span className={styles.score}>({formatPercent(topic.avg_pct, '—')})</span>
            <StatusBadge label={topic.label} />
          </Link>
        );
      })}
    </nav>
  );
}
