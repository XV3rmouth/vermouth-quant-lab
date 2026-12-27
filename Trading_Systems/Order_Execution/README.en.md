[한국어](README.md) | **English**

# Order Execution

Validate order specifications, track a simulated order through a durable journal, and distinguish order acceptance, open quantity, rejection, cancellation and fill status.

## Implementation — offline-tested

[orders.py](orders.py) provides a built-in in-memory broker simulator and a persistent local SQLite journal. The journal reserves an immutable ticket ID and specification before submission. A lost response leaves a blocking `UNKNOWN` state. New tickets are blocked while any active or uncertain ticket exists; even terminal tickets cannot be submitted again with the same ID. Explicit fill or rejection quantities must support the order-state classification; zero remaining quantity alone does not establish a fill.

Explicit approval is required for simulated submission and cancellation. An unresolved submission must be reconciled first. A restarted journal with no corresponding simulated broker evidence stays blocked rather than assuming a cancellation or submission failure. Interrupted in-flight transitions require manual review. The simulator is single-process and its simulated order book is not persistent. Cancellation can be simulated, but amendment, live API connectivity, venue-specific tick/lot rules, account buying-power controls and settlement are outside this implementation. No simulated plan is automatically submitted.

See [the offline example](../demo.py) for a lost receipt and reconciliation. Do not connect this simulator to a real broker or use its fills as evidence of real execution. Connecting any real or paper KIS broker would require an independently reviewed adapter and real account/order reconciliation controls.

[Back to Trading Systems](../README.en.md)
