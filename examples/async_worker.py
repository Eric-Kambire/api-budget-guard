"""Run with python -m examples.async_worker from the repository root.

The SQLite calls are synchronous and can briefly block the event loop,
especially under contention. For a busy service, offload blocking work to
threads and keep track of outstanding reservations if a task is cancelled.
"""
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from api_budget_guard import Budget, BudgetExceeded, money, usd


async def worker(budget, job):
    try:
        ticket = budget.reserve(usd("0.04"), key=job, label="summaries")
    except BudgetExceeded:
        print(job, "blocked before dispatch")
        return

    # All workers get a chance to reserve before the first one settles.
    await asyncio.sleep(0)
    # Simulate a successful response with a known final charge. If the
    # outcome is unknown, leave the hold pending for reconciliation.
    budget.settle(ticket, usd("0.03"))
    print(job, "settled")


async def main():
    with TemporaryDirectory() as folder:
        budget = Budget(Path(folder) / "demo.sqlite3", monthly_limit=usd("0.08"))
        await asyncio.gather(*(worker(budget, f"job-{i}") for i in range(3)))
        for report in budget.reports():
            print(report.period, money(report.spent), "spent,", money(report.held), "held")


if __name__ == "__main__":
    asyncio.run(main())
