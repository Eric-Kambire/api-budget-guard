"""Try a provider-shaped response without any SDK, network call or account."""
from pathlib import Path
from tempfile import TemporaryDirectory

from api_budget_guard import Budget, Rates, Usage, read_usage, usd

# Illustrative prices only. Replace them with your model's current USD rates.
rates = Rates(input="1.50", output="4", cached="0.15")
mock_response = {"usage": {"input_tokens": 800, "output_tokens": 120,
                           "input_tokens_details": {"cached_tokens": 200}}}

with TemporaryDirectory() as folder:
    ledger = Budget(Path(folder) / "demo.sqlite3", monthly_limit=usd(10))
    ceiling = rates.cost(Usage(input=1000, output=500))
    result = ledger.run(
        estimate=ceiling,
        send=lambda: mock_response,
        charge=lambda response: rates.cost(read_usage("openai", response["usage"])),
        key="draft-001", label="summarizer",
    )
    print(ledger.reports())
