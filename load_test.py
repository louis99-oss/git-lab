"""Wysyła jednocześnie n requestów do API i mierzy czas odpowiedzi
(krok 4 zadania: co się dzieje przy 10, 20, 30 równoczesnych zapytaniach?).

Przykłady:
    python load_test.py --count 10 --endpoint /analyze_img_sync
    python load_test.py --count 30 --endpoint /analyze_img
"""
import argparse
import time
from concurrent.futures import ThreadPoolExecutor

import httpx

API_URL = "http://127.0.0.1:8000"
IMAGE_URL = ("https://raw.githubusercontent.com/opencv/opencv/4.x/"
             "samples/data/basketball1.png")


def send(endpoint: str) -> tuple[int, float]:
    start = time.perf_counter()
    response = httpx.post(API_URL + endpoint, json={"url": IMAGE_URL},
                          timeout=300)
    return response.status_code, time.perf_counter() - start


def main() -> None:
    parser = argparse.ArgumentParser(description="Test obciążeniowy API")
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--endpoint", default="/analyze_img_sync")
    args = parser.parse_args()

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.count) as pool:
        results = list(pool.map(send, [args.endpoint] * args.count))
    total = time.perf_counter() - start

    times = [elapsed for _, elapsed in results]
    statuses = sorted({code for code, _ in results})
    print(f"{args.count} requestów do {args.endpoint}: statusy {statuses}")
    print(f"najszybsza odpowiedź: {min(times):.2f} s, "
          f"najwolniejsza: {max(times):.2f} s, łącznie: {total:.2f} s")


if __name__ == "__main__":
    main()
