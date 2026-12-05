import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { WeekProgress, WeekState } from '../../types';
import { formatPercent, WEEK_STATE_TEXT } from '../../utils';
import styles from './WeeklyProgressLineChart.module.css';

export interface WeeklyProgressLineChartProps {
  weeks: WeekProgress[];
}

interface WeeklyChartDatum {
  weekLabel: string;
  weekNo: number;
  state: WeekState;
  avgPct: number | null;
  done: number;
  assigned: number;
}

/**
 * Biểu đồ đường tiến bộ điểm trung bình theo từng tuần (Recharts) — FR07, NFR04, NFR11.
 * Giữ nguyên avgPct = null và connectNulls={false} để tuần tương lai / tuần trống KHÔNG bị vẽ thành 0%.
 */
export function WeeklyProgressLineChart({ weeks }: WeeklyProgressLineChartProps) {
  const data: WeeklyChartDatum[] = weeks.map((w) => ({
    weekLabel: `Tuần ${w.week_no}`,
    weekNo: w.week_no,
    state: w.state,
    avgPct: w.avg_pct,
    done: w.assessments_done,
    assigned: w.assessments_assigned,
  }));

  return (
    <section className={styles.card} aria-labelledby="weekly-chart-heading">
      <div className={styles.header}>
        <h2 id="weekly-chart-heading" className={styles.title}>
          Biểu đồ điểm trung bình theo tuần
        </h2>
        <p className={styles.subtitle}>
          So sánh kết quả các bài đã làm theo tuần giao bài (Tuần 1 → Tuần {weeks.length}).
        </p>
      </div>

      <div
        className={styles.chartBox}
        role="img"
        aria-label={`Biểu đồ đường điểm trung bình qua ${weeks.length} tuần`}
      >
        <ResponsiveContainer width="100%" height="100%" minWidth={280} minHeight={260}>
          <LineChart data={data} margin={{ top: 16, right: 28, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="weekLabel" tick={{ fontSize: 12, fill: '#334155' }} />
            <YAxis domain={[0, 100]} unit="%" tick={{ fontSize: 12, fill: '#334155' }} width={48} />
            <Legend verticalAlign="top" height={28} />
            <Tooltip
              formatter={(_val, _name, item) => {
                const d = item.payload as WeeklyChartDatum;
                const progressText =
                  d.state === 'future'
                    ? WEEK_STATE_TEXT[d.state]
                    : `${WEEK_STATE_TEXT[d.state]} · ${d.done}/${d.assigned} bài`;
                return [`${formatPercent(d.avgPct)} (${progressText})`, d.weekLabel];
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
            <Line
              type="monotone"
              dataKey="avgPct"
              name="Điểm TB tuần"
              stroke="#1d4ed8"
              strokeWidth={3}
              dot={{ r: 5, fill: '#1d4ed8' }}
              activeDot={{ r: 7 }}
              connectNulls={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <p className={styles.note}>
        Chú thích (NFR04): Các tuần sắp tới hoặc chưa có bài làm mang giá trị &ldquo;Chưa có dữ
        liệu&rdquo; và không bị vẽ thành điểm 0%.
      </p>
    </section>
  );
}
