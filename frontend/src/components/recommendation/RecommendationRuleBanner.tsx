import styles from './RecommendationRuleBanner.module.css';

/** Thanh giải thích công thức xếp hạng minh bạch (FR06, NFR05). */
export function RecommendationRuleBanner() {
  return (
    <aside className={styles.banner} aria-label="Cách hệ thống xếp hạng gợi ý">
      <span className={styles.title}>Cách hệ thống xếp hạng ưu tiên (NFR05):</span>
      <p className={styles.formula}>
        Điểm ưu tiên = 0,5 × (100 − Điểm TB) + 0,3 × (Tỷ lệ câu sai) + 0,2 × (Mức giảm). Hệ thống
        chỉ xét chủ đề đủ dữ liệu (≥ 2 bài đã làm) và hiển thị tối đa 5 gợi ý quan trọng nhất.
      </p>
    </aside>
  );
}
