"""Install Flask separately, then run python -m examples.flask_worker.

POST to http://127.0.0.1:5000/summary three times. The first two calls
succeed and the third exceeds the demo budget. Restart to reset the ledger.

For a real SDK, replace send() with the provider call and calculate the charge
from final usage. Include all possible charges in the estimate. Use a persistent
local ledger shared by your workers and reconcile holds after uncertain calls.
"""
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Flask

from api_budget_guard import Budget, BudgetExceeded, usd


def send():
    return {"summary": "A fictional response.", "cost": "0.03"}


def create_app(path):
    app = Flask(__name__)
    budget = Budget(path, monthly_limit=usd("0.08"))

    @app.post("/summary")
    def summary():
        try:
            result = budget.run(
                estimate=usd("0.04"),
                send=send,
                charge=lambda response: usd(response["cost"]),
                label="summaries",
            )
        except BudgetExceeded:
            return {"error": "Budget exceeded"}, 429
        return {"summary": result["summary"]}

    return app


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        create_app(Path(folder) / "demo.sqlite3").run(use_reloader=False)
