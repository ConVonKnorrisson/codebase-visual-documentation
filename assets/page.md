# When does fulfilment start?

[Back to commerce](index.md)

The broker may accept an order before the warehouse starts work.

![Orders publishes an event. The broker acknowledges receipt and later delivers it to Fulfilment.](handoff.svg)

## Follow one order

1. Orders publishes OrderAccepted v2.
2. The broker confirms receipt to Orders.
3. Fulfilment schedules shipping on delivery.

## Where to check

| Claim | Evidence | Confidence |
|---|---|---|
| Shipping starts on delivery | Link the publisher, handler and contract test | Example only |

## What happens if delivery fails?

Link the verified retry policy or identify this as an open question.
