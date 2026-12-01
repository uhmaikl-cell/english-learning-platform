"""
Бенчмарк производительности REST API EngTruck (День 23).
Замеряет среднее (mean), медианное (p50), 95-й процентиль (p95) и max время отклика.
Целевой SLA: p95 < 100 мс.

Запуск:
    python tests/benchmark_api.py
"""
import os
import sys
import time
import statistics

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

from fastapi.testclient import TestClient
from main import app


def measure(client: TestClient, method: str, url: str, headers=None, runs: int = 40):
    latencies_ms = []
    # Прогрев
    getattr(client, method)(url, headers=headers)

    for _ in range(runs):
        t0 = time.perf_counter()
        resp = getattr(client, method)(url, headers=headers)
        dt = (time.perf_counter() - t0) * 1000.0
        assert resp.status_code < 400, f"{method.upper()} {url} failed with {resp.status_code}"
        latencies_ms.append(dt)

    latencies_ms.sort()
    mean_ms = statistics.mean(latencies_ms)
    p50_ms = statistics.median(latencies_ms)
    p95_idx = min(len(latencies_ms) - 1, int(len(latencies_ms) * 0.95))
    p95_ms = latencies_ms[p95_idx]
    max_ms = latencies_ms[-1]
    return mean_ms, p50_ms, p95_ms, max_ms


def run_benchmark():
    with TestClient(app) as client:
        login_res = client.post("/api/auth/login", json={"email": "teacher@mkp.by", "password": "teacher123"})
        assert login_res.status_code == 200, "Seeded teacher@mkp.by account required (run python seed.py)"
        token = login_res.json()["access_token"]
        hdr = {"Authorization": f"Bearer {token}"}

        endpoints = [
            ("GET", "/api/health", None),
            ("GET", "/api/announcements/active", None),
            ("GET", "/api/lessons/tree?level=A1", hdr),
            ("GET", "/api/lessons/tree?level=C2", hdr),
            ("GET", "/api/lessons/1/study", hdr),
            ("GET", "/api/user/profile", hdr),
            ("GET", "/api/teacher/analytics", hdr),
        ]

        print("\n=== API Performance Benchmark (40 runs per endpoint) ===")
        print(f"{'Endpoint':<38} | {'Mean (ms)':>10} | {'p50 (ms)':>9} | {'p95 (ms)':>9} | {'Max (ms)':>9}")
        print("-" * 85)

        all_p95_ok = True
        for method, url, h in endpoints:
            mean_ms, p50_ms, p95_ms, max_ms = measure(client, method.lower(), url, headers=h, runs=40)
            status_flag = "OK" if p95_ms < 100.0 else "SLOW"
            if p95_ms >= 100.0:
                all_p95_ok = False
            print(f"{url:<38} | {mean_ms:>10.2f} | {p50_ms:>9.2f} | {p95_ms:>8.2f}* | {max_ms:>9.2f} [{status_flag}]")

        print("-" * 85)
        print("SLA Check (p95 < 100 ms):", "PASSED" if all_p95_ok else "WARNING")


if __name__ == "__main__":
    run_benchmark()
