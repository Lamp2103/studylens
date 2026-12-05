import styles from './RecommendationRuleBanner.module.css';

/** Thanh giải thích công thức xếp hạng và ví dụ minh họa minh bạch (FR06, NFR05). */
export function RecommendationRuleBanner() {
  return (
    <aside className={styles.banner} aria-label="Cách hệ thống xếp hạng gợi ý">
      <span className={styles.title}>Cách hệ thống xếp hạng ưu tiên (NFR05):</span>
      <p className={styles.formula}>
        Điểm ưu tiên = 0,5 × (100 − Điểm TB) + 0,3 × (Tỷ lệ câu sai) + 0,2 × (Mức giảm). Hệ thống
        chỉ xét chủ đề đủ dữ liệu (≥ 2 bài đã làm) và hiển thị tối đa 5 gợi ý quan trọng nhất.
      </p>

      <details className={styles.details}>
        <summary className={styles.summary}>
          Xem ví dụ cách đọc điểm ưu tiên và 3 điều kiện gợi ý
        </summary>
        <div className={styles.exampleBox}>
          <strong>Một chủ đề được đưa vào danh sách khi thỏa ít nhất 1 trong 3 điều kiện:</strong>
          <ul className={styles.ruleList}>
            <li>
              <strong>Điểm trung bình thấp:</strong> Điểm TB chủ đề dưới 50% (nhãn <em>Yếu</em>).
            </li>
            <li>
              <strong>Tỷ lệ câu sai cao:</strong> Tổng số câu sai chiếm từ 40% trở lên trên các bài
              đã làm.
            </li>
            <li>
              <strong>Xu hướng giảm:</strong> Bài gần nhất giảm từ 10 điểm % trở lên so với bài liền
              trước (áp dụng cho chủ đề chưa đạt mức <em>Mạnh</em>).
            </li>
          </ul>
          <p>
            <strong>Ví dụ minh họa:</strong> Chủ đề có điểm TB 25% (mức độ cần cải thiện 75), tỷ lệ
            sai 75% và giảm 10 điểm % sẽ có điểm ưu tiên khoảng <strong>66,7 / 100</strong> — xếp ưu
            tiên cao hơn chủ đề có điểm TB 45%.
          </p>
        </div>
      </details>
    </aside>
  );
}
