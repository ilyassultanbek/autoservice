"""Жүктеме беру (3-сценарий). Тек стандартты кітапхана — ештеңе орнатудың қажеті жоқ.

Қолдану:
    python scripts/load_test.py --url http://localhost:8080/cars --workers 30 --seconds 60 --key <API кілт>
"""
import argparse
import threading
import time
import urllib.error
import urllib.request
from collections import Counter


def worker(url, key, stop_at, stats, lock, latencies):
    headers = {"X-API-Key": key} if key else {}
    while time.time() < stop_at:
        req = urllib.request.Request(url, headers=headers)
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                r.read()
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception:
            code = "error"
        dt = time.perf_counter() - t0
        with lock:
            stats[code] += 1
            latencies.append(dt)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://localhost:8080/cars")
    p.add_argument("--workers", type=int, default=30)
    p.add_argument("--seconds", type=int, default=60)
    p.add_argument("--key", default="", help="X-API-Key (аутентификация қосулы болса)")
    a = p.parse_args()

    stats, lock, latencies = Counter(), threading.Lock(), []
    stop_at = time.time() + a.seconds
    threads = [threading.Thread(target=worker, args=(a.url, a.key, stop_at, stats, lock, latencies),
                                daemon=True) for _ in range(a.workers)]
    print(f"Жүктеме: {a.workers} ағын, {a.seconds} сек -> {a.url}")
    for t in threads:
        t.start()
    while any(t.is_alive() for t in threads):
        time.sleep(5)
        with lock:
            print(f"  ... {sum(stats.values())} сұраныс, кодтар: {dict(stats)}")

    total = sum(stats.values())
    latencies.sort()
    p95 = latencies[int(len(latencies) * 0.95) - 1] if latencies else 0
    print("\n===== Нәтиже =====")
    print(f"Барлығы: {total} сұраныс, {total / a.seconds:.1f} req/s")
    print(f"Кодтар: {dict(stats)}")
    print(f"Кешігу p95: {p95 * 1000:.0f} ms")


if __name__ == "__main__":
    main()
