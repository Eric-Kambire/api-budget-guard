"""Measure offline ledger throughput with concurrent workers and verify accounting."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from api_budget_guard import Budget


def benchmark(requests, workers):
    if requests < 1 or workers < 1:
        raise ValueError("Both values must be positive")
    with TemporaryDirectory() as tmp:
        budget = Budget(Path(tmp) / "bench.sqlite3", monthly_limit=requests * 2)
        start = perf_counter()

        def one(i):
            ticket = budget.reserve(2, key=str(i))
            budget.settle(ticket, 1)

        with ThreadPoolExecutor(max_workers=workers) as executor:
            for _ in executor.map(one, range(requests)):
                pass
        elapsed = perf_counter() - start
        row = budget.reports()[0]
        if (row.spent, row.requests, row.pending, row.held) != (requests, requests, 0, 0):
            raise RuntimeError("Unexpected ledger totals")
        print(f"{requests} reservations and settlements in {elapsed:.2f}s "
              f"({requests / elapsed:.1f} requests/s, {workers} workers)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=int, default=1000)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    benchmark(args.requests, args.workers)
