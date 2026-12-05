"""Script đo hiệu năng (NFR02) cho mọi endpoint GET trên dữ liệu mô phỏng (W4-B3).

Chạy từ thư mục `backend/`:
    python scripts/benchmark_get_endpoints.py
"""

from __future__ import annotations

import math
import os
import platform
import sqlite3
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from statistics import mean

import anyio
import httpx
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from alembic.config import Config  # noqa: E402

from alembic import command  # noqa: E402
from app.analytics.constants import VN_TZ  # noqa: E402
from app.core.database import create_db_engine, get_db  # noqa: E402
from app.core.security import clear_revoked_tokens  # noqa: E402
from app.main import app  # noqa: E402
from app.seed.seed_data import DEFAULT_PASSWORD, seed_demo_data  # noqa: E402

NOW = datetime(2026, 11, 12, 18, 0, tzinfo=VN_TZ)
ITERATIONS = 20
TARGET_MS = 2000.0

GET_ENDPOINTS = [
    ("GET /health", "/health", False),
    ("GET /auth/me", "/auth/me", True),
    ("GET /dashboard/summary", "/dashboard/summary", True),
    ("GET /topics", "/topics", True),
    ("GET /topics/4/results", "/topics/4/results", True),
    ("GET /analysis/strengths-weaknesses", "/analysis/strengths-weaknesses", True),
    ("GET /recommendations (cached)", "/recommendations", True),
    ("GET /progress/weekly", "/progress/weekly", True),
]


def _p95(samples: list[float]) -> float:
    ordered = sorted(samples)
    idx = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return ordered[idx]


def run_benchmark(
    iterations: int = ITERATIONS,
) -> tuple[dict[str, str], list[dict[str, float | str]]]:
    """Chạy benchmark trên DB SQLite tạm đã migrate + seed và trả (môi trường, bảng kết quả)."""
    clear_revoked_tokens()
    with tempfile.TemporaryDirectory(prefix="studylens-bench-") as tmp_dir:
        db_url = f"sqlite:///{Path(tmp_dir) / 'bench.db'}"
        cfg = Config(str(BACKEND_DIR / "alembic.ini"))
        cfg.set_main_option("sqlalchemy.url", db_url)
        command.upgrade(cfg, "head")

        engine = create_db_engine(db_url)
        SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

        with SessionLocal() as seed_session:
            seed_demo_data(seed_session, now=NOW)
            seed_session.commit()

        def _override_db():
            with SessionLocal() as db:
                yield db

        app.dependency_overrides[get_db] = _override_db
        results: list[dict[str, float | str]] = []

        async def _measure() -> None:
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://bench") as client:
                login_res = await client.post(
                    "/auth/login",
                    json={"username": "sv02", "password": DEFAULT_PASSWORD},
                )
                assert login_res.status_code == 200
                headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

                # Đo riêng lần đầu tạo lười GET /recommendations (cold)
                t0 = time.perf_counter()
                cold_res = await client.get("/recommendations", headers=headers)
                cold_ms = (time.perf_counter() - t0) * 1000.0
                assert cold_res.status_code == 200
                results.append(
                    {
                        "endpoint": "GET /recommendations (cold/lazy-create)",
                        "min_ms": cold_ms,
                        "avg_ms": cold_ms,
                        "p95_ms": cold_ms,
                        "max_ms": cold_ms,
                    }
                )

                for label, path, needs_auth in GET_ENDPOINTS:
                    req_headers = headers if needs_auth else {}
                    # 1 lượt làm ấm
                    warm = await client.get(path, headers=req_headers)
                    assert warm.status_code == 200, (path, warm.status_code)

                    samples: list[float] = []
                    for _ in range(iterations):
                        start = time.perf_counter()
                        res = await client.get(path, headers=req_headers)
                        elapsed_ms = (time.perf_counter() - start) * 1000.0
                        assert res.status_code == 200
                        samples.append(elapsed_ms)

                    results.append(
                        {
                            "endpoint": label,
                            "min_ms": min(samples),
                            "avg_ms": mean(samples),
                            "p95_ms": _p95(samples),
                            "max_ms": max(samples),
                        }
                    )

        try:
            anyio.run(_measure)
        finally:
            app.dependency_overrides.clear()
            engine.dispose()
            clear_revoked_tokens()

    env_info = {
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "python": platform.python_version(),
        "sqlite": sqlite3.sqlite_version,
        "cpu_count": str(os.cpu_count() or 1),
        "iterations": str(iterations),
        "profile": "sv02 (1 môn, 6 chủ đề, 18 bài đánh giá, 5 sinh viên mô phỏng)",
    }
    return env_info, results


def main() -> None:
    env_info, rows = run_benchmark()
    print("=== Môi trường kiểm thử hiệu năng (NFR02) ===")
    for key, val in env_info.items():
        print(f"- {key}: {val}")
    print()
    print("| Endpoint | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) | NFR02 (< 2000 ms) |")
    print("|---|---:|---:|---:|---:|---|")
    all_ok = True
    for row in rows:
        max_ms = float(row["max_ms"])
        passed = max_ms < TARGET_MS
        all_ok = all_ok and passed
        status_text = "ĐẠT" if passed else "KHÔNG ĐẠT"
        print(
            f"| `{row['endpoint']}` | {float(row['min_ms']):.2f} | {float(row['avg_ms']):.2f} "
            f"| {float(row['p95_ms']):.2f} | {max_ms:.2f} | {status_text} |"
        )
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
