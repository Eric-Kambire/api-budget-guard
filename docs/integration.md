# Integrating a provider

The library accepts dictionaries with final text-token counts. Pass the nested usage object, not the whole SDK response. Convert SDK types to JSON-style dictionaries first. Call the pricing helper once with final, aggregated usage, even for streams. Repeated cumulative usage events should not be added together.

| Adapter | Input dictionary | Handling |
| --- | --- | --- |
| `openai` | `usage` from Chat Completions or Responses | Separates cached and cache-write input from prompt or input totals. Uses the reported completion or output total. |
| `anthropic` | Messages `usage` | Adds cache reads and writes as separate categories. One rate per category. |
| `gemini` | REST `usageMetadata` | Separates cached prompt tokens and adds thought tokens to candidate tokens. |
| `xai` | Chat or Responses `usage` | Compares total tokens with the input and output sum to avoid counting reasoning twice. Ambiguous totals raise an error. |

```python
from api_budget_guard import Rates, Usage, read_usage, money

usage = read_usage("anthropic", {
    "input_tokens": 100, "output_tokens": 50,
    "cache_read_input_tokens": 15, "cache_creation_input_tokens": 20,
})
rates = Rates(input="1", output="2", cached="0.10", written="1.25")
assert usage == Usage(100, 50, 15, 20)
assert money(rates.cost(usage)) == "$0.000227"
```

Rates are examples in USD per million tokens. Check your own contract, model, region and billing tier. For mixed cache lifetimes, audio, images, search or other separately priced operations, supply a custom charge function or use the provider's final invoice amount. The helpers do not infer unreported charges. Rates can have up to six decimal places. Costs round up to the nearest microdollar after summing all categories. A free request can bypass the guard if you know it will never incur a charge. Reservations must be positive.

## Wrap an OpenAI Chat Completions request

Install the optional SDK with `python -m pip install openai` and configure
`OPENAI_API_KEY` in your environment. Running this example can incur a charge.
Replace the fictional rates with your model's rates first. The input ceiling
assumes only the short fixed message below, including message overhead.
Recalculate it if you change the prompt or add tools.

```python
from openai import OpenAI

from api_budget_guard import Budget, BudgetExceeded, Rates, Usage, read_usage, usd

client = OpenAI(max_retries=0)
budget = Budget("chat.sqlite3", monthly_limit=usd("1.00"))
rates = Rates(input="1.50", output="4.00", cached="0.15")
output_limit = 128


def send():
    return client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Suggest a name for a blue bicycle."}],
        max_completion_tokens=output_limit,
    ).model_dump(exclude_none=True)


try:
    result = budget.run(
        estimate=rates.cost(Usage(input=256, output=output_limit)),
        send=send,
        charge=lambda response: rates.cost(read_usage("openai", response["usage"])),
        label="bike-names",
    )
except BudgetExceeded as error:
    print("Blocked before dispatch:", error)
else:
    print(result["choices"][0]["message"]["content"])
```

Pass `send` as a function. Calling `send()` when constructing the arguments
would contact the provider before the reservation. If the budget blocks the
request, the SDK makes no network call. Automatic SDK retries are disabled
so the estimate covers one attempt. If the outcome is uncertain or usage
is missing, reconcile the pending hold before retrying.

## Recovery and retries

For fine-grained control or async workloads, use the lower-level API around your own call. The SQLite methods are synchronous. In an event loop, move blocking work to a worker thread.

```python
from api_budget_guard import Budget, usd

ledger = Budget("jobs.sqlite3", monthly_limit=usd(20))
ticket = ledger.reserve(usd("0.25"), label="batch", key="job-42")
# Persist the ticket alongside your job before dispatch.
# After verification, record the true charge, here simulated as $0.09.
ledger.settle(ticket, usd("0.09"))
```

- `Budget.open(path)` reads configured caps. In v0.1, the caps are fixed per file. Starting a fresh ledger also starts new balances. Never switch files to reset an active budget unintentionally.
- `pending()` includes unresolved tickets from prior months. They remain in their original windows. The app never expires a hold on the assumption that an API call was free. `pending_details()` returns the same holds oldest first with their original UTC date and label, and never includes request keys.
- `settle(ticket, amount)` is idempotent for the same amount. A different amount raises `ValueError`. Confirm billing before settling. `cancel` settles at zero.
- Keys are unique for the life of the ledger. Reuse of a key cannot dispatch a second call. Retries performed inside your SDK are invisible to the library. Account for them in your bound or manage retries explicitly.
- There is no automatic pruning. Keep the database on a local disk. Back it up with SQLite's online backup API or when no process is writing. Use a dedicated service for multi-host deployments.
