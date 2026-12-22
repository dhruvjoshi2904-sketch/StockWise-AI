# Resit additional work

The resit branch adds stricter validation for inventory movements and stock receiving. It also checks available batch stock under a row lock before recording sales or waste, while retaining the PostgreSQL trigger as a database-level safeguard.

See [docs/RESIT_ADDITIONAL_WORK.md](docs/RESIT_ADDITIONAL_WORK.md) for the implementation summary and required integration checks. Automated validation tests are in `tests/test_inventory_validation.py`.

Run the automated tests with:

```powershell
python -m pip install pytest
python -m pytest tests/test_inventory_validation.py -v
```

Database integration checks are not marked as passed until executed against the local PostgreSQL database.
