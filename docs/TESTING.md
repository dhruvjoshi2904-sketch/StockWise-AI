# StockWise AI - Software Testing Documentation

## 1. Introduction

This document records the functional and database testing performed for StockWise AI. Results are separated into previously observed checks, new automated validation tests, and database integration checks that still need to be executed.

## 2. Testing environment

| Component | Technology |
|---|---|
| Operating System | Windows |
| Programming Language | Python |
| User Interface | Streamlit |
| Database | PostgreSQL |
| Database Connector | Psycopg |
| Testing Environment | Local development environment |

## 3. Previously observed functional checks

The following operations were previously confirmed during local application use:

- PostgreSQL database connection.
- Dashboard statistics displayed.
- A test product was created.
- Inventory batches were received and reflected in product stock.
- A `SELL` movement was recorded and stock decreased.
- A `WASTE` movement was recorded and stock decreased.
- Expiry Management and Reports & Insights pages displayed.

These observations do not constitute a complete automated test suite.

## 4. Resit additions

The resit update adds:
- Positive whole-number validation for batch IDs and quantities.
- Validation of supported movement types (`SELL` and `WASTE`).
- A check that the batch exists.
- A check that available stock is sufficient before a movement.
- Row locking with `SELECT ... FOR UPDATE` during the balance check.
- Retention of the PostgreSQL trigger as the database-level safeguard.
- Input validation for stock receiving.
- Automated unit tests for input validation.
- A corrected dashboard aggregation query to avoid multiplying batch values.

## 5. Automated unit tests

Run:

```powershell
python -m pip install pytest
python -m pytest tests/test_inventory_validation.py -v
```

Record the actual result after running the command. Do not report a pass until the test output confirms it.

## 6. Database integration test cases

| Test ID | Test | Expected result | Status |
|---|---|---|---|
| DB01 | Valid sale within available stock | Quantity decreases correctly | To execute |
| DB02 | Sale greater than available stock | Rejected; quantity unchanged | To execute |
| DB03 | Zero, negative, or decimal movement quantity | Rejected | To execute |
| DB04 | Nonexistent batch ID | Rejected | To execute |
| DB05 | Valid stock receipt | One receipt movement; quantity increases once | To execute |
| DB06 | Invalid receipt quantity or negative cost | Rejected | To execute |

## 7. Conclusion

The application already supports product management, stock receiving, sales, waste recording, expiry monitoring, and reporting. The resit additions strengthen validation and transaction safety. Final database integration results must be recorded after the tests are run locally.
