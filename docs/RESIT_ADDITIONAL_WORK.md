# StockWise AI - Resit Additional Work and Testing

## Additional database work

The resit development adds application-level validation around inventory movements.

- Batch IDs and quantities must be positive whole numbers.
- Only `SELL` and `WASTE` are accepted by the movement function.
- A batch must exist before a movement can be recorded.
- The available quantity is checked before a sale or waste movement.
- The batch row is locked with `SELECT ... FOR UPDATE` while the balance is checked.
- The existing PostgreSQL trigger remains the final safeguard and rejects a movement that would make stock negative.
- Stock receiving validates identifiers, quantity, batch code, and non-negative unit cost.
- Receiving a batch and inserting its `RECEIVE` movement occur in one database transaction.
- Dashboard totals aggregate batches before joining to products to avoid multiplying inventory value when a product has multiple batches.

## Unit tests

`tests/test_inventory_validation.py` tests the pure input-validation functions. Run:

```powershell
python -m pip install pytest
python -m pytest tests/test_inventory_validation.py -v
```

These tests do not require a live database because they test validation before database access.

## Database integration checks still to perform

Use a disposable test batch, not a real stock batch.

1. Record a valid sale smaller than the available quantity. Confirm stock decreases by the sale quantity.
2. Attempt a sale larger than the available quantity. Confirm the application reports insufficient stock and the batch quantity remains unchanged.
3. Attempt a waste quantity of zero, a negative quantity, and a decimal quantity. Confirm each is rejected.
4. Attempt a movement for a nonexistent batch ID. Confirm it is rejected.
5. Receive a valid batch. Confirm exactly one `RECEIVE` movement is recorded and stock increases once.
6. Attempt to receive zero quantity or a negative unit cost. Confirm the request is rejected.

Do not mark these database integration checks as passed until they have been run against the local PostgreSQL database and the results have been observed.

## Evidence to capture for the resit

- Screenshot of a successful valid sale and the updated stock quantity.
- Screenshot of an insufficient-stock rejection.
- Screenshot of a rejected invalid quantity.
- SQL query output showing the batch balance before and after the valid movement.
- Pytest output showing the input-validation test results.
