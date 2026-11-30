"""Every number in the written deliverables must trace to a pipeline output."""
import pytest

from src import config
from src.number_trace import check

DOCS = ["reports/research_paper/research_paper.md", "reports/executive_summary/executive_summary.md",
        "DATA_QUALITY_REPORT.md", "reports/presentation/presentation.md", "README.md"]


@pytest.mark.parametrize("doc", DOCS)
def test_numbers_trace_to_outputs(doc):
    path = config.ROOT / doc
    if not path.exists() or not (config.OUTPUTS_DIR / "tables" / "key_figures.json").exists():
        pytest.skip("document or outputs not present")
    assert check(str(path)) == []
