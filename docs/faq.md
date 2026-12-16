# Operating a shared budget

## A request timed out. Can I release its hold?

A timeout can happen after the provider accepted the request. Run
`api-budget-guard --db local.sqlite3 pending --verbose` to find the original
date, label, ticket and reserved amount. Compare the ticket saved with your
job against provider records. Leave the hold pending if the charge is unknown.

- For a confirmed charge of $0.08, run `api-budget-guard --db local.sqlite3 settle TICKET 0.08`.
- For a confirmed zero charge, run `api-budget-guard --db local.sqlite3 cancel TICKET`.

Replace `TICKET` with the reservation ID. See [recovery and retries](integration.md#recovery-and-retries).

## Why is a ticket from last month still pending?

`pending` lists open holds across months. Settlement updates the reservation's
original UTC windows, even if the bill arrives later. Check current balances
with `api-budget-guard --db local.sqlite3 status`. An old ticket can still
affect an overlapping weekly window.

## Why do workers disagree near midnight?

Check the system clock and synchronize it before dispatching more work.
The ledger uses UTC calendar boundaries. A skewed clock can put a reservation
in the wrong day. Changing the display time zone will not fix that.
See [what this protects](../README.md#what-this-protects).

## Can workers on different machines share the SQLite file?

Keep a budget on one machine with reliable local file locking. Give every
worker the same absolute path and limits. Relative paths in different working
directories can create separate budgets. For multiple hosts, put the ledger
behind one service. See [integration limits](integration.md#recovery-and-retries).

## Can I reuse a request key after cancellation?

No. Cancellation records a zero charge and preserves the key. A repeated key
raises `DuplicateRequest` before dispatch. Use a fresh key only for a genuinely
new request. See [recovery and retries](integration.md#recovery-and-retries).

## Why is my balance negative?

The final charge can exceed the estimate. The ledger records the full amount
and blocks new reservations in the affected window. Check
`api-budget-guard --db local.sqlite3 status` and revisit your estimate,
including retries and any charges outside the token counts.

## Is it safe to publish the dashboard?

Keep the static HTML private. It contains spending and labels. Store it outside
public web directories and source control. Use fictional data for a public
demo with `api-budget-guard demo --html demo.html` and a fresh output path.
See [security and privacy](../SECURITY.md).
