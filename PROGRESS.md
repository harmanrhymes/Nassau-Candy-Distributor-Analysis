# Progress Tracker

## Phase 0: Planning & data verification: COMPLETE, awaiting decision approval

**Done (2026-11-30)**
- Project skeleton, `.venv` (pandas 3.1.1, numpy 2.5.5, pytest 9.2.0).
- Raw CSV copied to `data/raw/` (read-only). SHA-256: `6ae9208e77ce410e90073b19813d29f89853ce9f3cce43d41f9643781696e94f`.
- Official brief saved verbatim: `OFFICIAL_BRIEF_UNIFIED_MENTOR.md`.
- `src/data_validation.py`: **32/32 preliminary claims in the brief CONFIRMED** by execution
  (output: `outputs/validation/preliminary_verification.csv`).
- Reference tables written (`data/reference/`); all 15 mapping names match the CSV exactly.
- Tests: `pytest -q` gives **7 passed** (synthetic fixture, logic only).

**New findings beyond the brief (verified by execution)**
1. Order ID = `Country-Year-CustomerID-ProductID` in 10,194/10,194 rows, so it is a customer-product key, not an order (D-15).
2. Customer ID acts like an order/basket number: 5,023/5,044 have one order date (D-16).
3. Order ID year runs exactly 3 years behind the order date, in a fixed pattern (D-21).
4. 449 US postal codes lost their leading zero (all New England/NJ). Canadian codes are 3-character prefixes (D-17).
5. Fizzy Lifting Drinks' Product ID prefix `OTH-` supports the reference division "Other" (D-03).
6. Duplicate candidates: 307 groups / 620 rows; excess 313 rows = 3,499.51 sales, 2,366.39 GP, 987 units.
7. Kazookles margin 7.69%: the only product under 40%. Lickable Wallpaper: 7,860 sales at 50% margin.

**Next step:** analyst approves or amends D-01 to D-21, then Phase 1 (data quality report + cleaning).
