import { Link, useNavigate } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { Label, TopicStat } from '../../types';
import { formatPercent, LABEL_TEXT } from '../../utils';
import { StatusBadge } from '../common';
import styles from './TopicScoreBarChart.module.css';

export interface TopicScoreBarChartProps {
  topics: TopicStat[];
}

const BAR_COLOR_BY_LABEL: Record<Label, string> = {
  strong: '#15803d',
  medium: '#b45309',
  weak: '#b91c1c',
  insufficient: '#64748b',
  no_data: '#94a3b8',
};

interface ChartDatum {
  id: number;
  name: string;
  shortName: string;
  avgPct: number | null;
  chartValue: number | null;
  label: Label;
  done: number;
  assigned: number;
}

function shortenTopicName(name: string): string {
  return name.length > 16 ? `${name.slice(0, 15)}…` : name;
}

/**
 * Biểu đồ cột điểm trung bình theo từng chủ đề (Recharts) — FR02, FR03, FR04, NFR11.
 * Kèm đường ngưỡng 75% (Mạnh) / 50% (Trung bình) và danh sách đối chiếu có nhãn chữ.
 * Giữ nguyên chartValue = null khi avg_pct = null để không vẽ nhầm thành điểm 0% (NFR04).
 */
export function TopicScoreBarChart({ topics }: TopicScoreBarChartProps) {
  const navigate = useNavigate();

  const chartData: ChartDatum[] = topics.map((t) => ({
    id: t.id,
    name: t.name,
    shortName: shortenTopicName(t.name),
    avgPct: t.avg_pct,
    chartValue: t.avg_pct,
    label: t.label,
    done: t.assessments_done,
    assigned: t.assessments_assigned,
  }));

  return (
    <section className={styles.panel} aria-labelledby="topic-chart-heading">
      <div className={styles.header}>
        <h2 id="topic-chart-heading" className={styles.title}>
          Điểm trung bình theo chủ đề
        </h2>
        <p className={styles.subtitle}>
          Ngưỡng phân loại: ≥ 75% Mạnh · 50–74,9% Trung bình · &lt; 50% Yếu (nhấp vào chủ đề để xem
          chi tiết).
        </p>
      </div>

      <div
        className={styles.chartBox}
        role="img"
        aria-label={`Biểu đồ cột so sánh điểm trung bình của ${topics.length} chủ đề theo phần trăm`}
      >
        <ResponsiveContainer width="100%" height="100%" minWidth={280} minHeight={260}>
          <BarChart data={chartData} margin={{ top: 16, right: 24, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="shortName" tick={{ fontSize: 12, fill: '#334155' }} />
            <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 12, fill: '#334155' }} width={48} />
            <Tooltip
              formatter={(_val, _name, item) => {
                const d = item.payload as ChartDatum;
                return [
                  `${formatPercent(d.avgPct)} (${LABEL_TEXT[d.label]} · ${d.done}/${d.assigned} bài)`,
                  d.name,
                ];
              }}
            />
            <ReferenceLine
              y={75}
              stroke="#15803d"
              strokeDasharray="4 4"
              label={{
                value: 'Mạnh (75%)',
                position: 'insideTopRight',
                fontSize: 11,
                fill: '#166534',
              }}
            />
            <ReferenceLine
              y={50}
              stroke="#b45309"
              strokeDasharray="4 4"
              label={{
                value: 'TB (50%)',
                position: 'insideTopRight',
                fontSize: 11,
                fill: '#92400e',
              }}
            />
            <Bar
              dataKey="chartValue"
              radius={[4, 4, 0, 0]}
              cursor="pointer"
              onClick={(entry) => {
                const datum = entry as unknown as ChartDatum;
                if (typeof datum?.id === 'number') {
                  navigate(`/topics/${datum.id}`);
                }
              }}
            >
              {chartData.map((entry) => (
                <Cell key={entry.id} fill={BAR_COLOR_BY_LABEL[entry.label]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      <ul className={styles.topicList} aria-label="Danh sách điểm và nhãn theo chủ đề">
        {topics.map((topic) => (
          <li key={topic.id}>
            <Link to={`/topics/${topic.id}`} className={styles.topicItemLink}>
              <span className={styles.topicName}>{topic.name}</span>
              <span className={styles.topicRight}>
                <span className={styles.topicScore}>{formatPercent(topic.avg_pct, '—')}</span>
                <StatusBadge label={topic.label} />
              </span>
            </Link>
          </li>
        ))}
      </ul>

      <p className={styles.note}>
        Chú thích (NFR04, NFR11): Nhãn chữ luôn đi kèm giá trị %; chủ đề chưa có bài làm hiển thị
        &ldquo;Chưa có dữ liệu&rdquo; (khác với điểm 0%).
      </p>
    </section>
  );
}
