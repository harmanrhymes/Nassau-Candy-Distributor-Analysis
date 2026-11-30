# CLAUDE.md: Working rules for this project

Project: Product Line Profitability & Margin Performance Analysis, Nassau Candy Distributor
(Unified Mentor). Analyst: Harmandeep Singh. The full brief is in PROJECT_REQUIREMENTS.md.

## On every session start
1. Read PROGRESS.md, DECISION_LOG.md and PROJECT_PLAN.md before doing anything.
2. Do not redo completed phases. Continue from the "Next step" in PROGRESS.md.

## Non-negotiable rules
- Never modify `data/raw/`. All transformations write to `data/processed/` or `outputs/`.
- Every number in reports, the dashboard or the summary must come from pipeline output files.
- Gross margin is always revenue-weighted: `100 * SUM(gross_profit) / SUM(sales)`.
- This is gross profit (sales minus recorded manufacturing cost). Never call it net/operating profit.
- Currency is unconfirmed: write "currency units", never "$", "USD" or "CAD".
- Ship Date and Order ID year are quarantined: no logistics or delivery metrics.
- No elasticity, promotion or demand claims (no price variation or promo data exists).
- KPI logic lives once in `src/metrics.py`; notebooks, dashboard and tests import it.
- Run `pytest` before marking any phase complete; record actual results in PROGRESS.md.
- Pending decisions in DECISION_LOG.md need the analyst's approval before they are relied on.

## Commands (Linux/macOS; Windows equivalents in README.md)
- Tests: `.venv/bin/python -m pytest -q`
- Data audit: `.venv/bin/python -m src.data_validation`
- Full pipeline: `.venv/bin/python -m src.pipeline` → SQL: `-m src.sql_runner` → figures: `-m src.report_figures`
- Notebooks: `.venv/bin/python -m src.build_notebooks` · Dashboard: `.venv/bin/streamlit run dashboard/app.py`
- Number tracing for any report: `.venv/bin/python -m src.number_trace <file.md>`
- Report exports: pandoc (DOCX), then `node reports/render_pdf.js <html> <pdf> [a4|slides]` (PDF)
