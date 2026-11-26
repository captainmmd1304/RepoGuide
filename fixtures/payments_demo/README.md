# Payments demo

## Charging a payment

The worker submits a payment ID to a charge callback and returns the receipt.

## Retry policy

Transient gateway errors trigger retries. The retry limit counts retries after
the initial attempt. A permanent gateway error reaches the caller immediately.
