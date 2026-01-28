"""
Unit tests for lineage builder.
"""

import pytest
from src.lineage.lineage_builder import LineageBuilder


@pytest.fixture
def lineage_builder():
    """Create lineage builder with test config."""
    return LineageBuilder("tests/fixtures/test_lineage.yaml")


def test_get_downstream_tables(lineage_builder):
    """Test getting downstream tables."""
    tables = lineage_builder.get_impacted_tables("adf-pipeline:net_sales_etl")
    
    assert len(tables) == 1
    assert tables[0].id == "uc-table:finance.curated.net_sales"
    assert tables[0].type == "uc_table"


def test_get_downstream_reports(lineage_builder):
    """Test getting downstream reports."""
    reports = lineage_builder.get_impacted_reports("adf-pipeline:net_sales_etl")
    
    assert len(reports) == 2
    report_names = {r.name for r in reports}
    assert "Finance Executive Dashboard" in report_names
    assert "AP Daily Close Report" in report_names


def test_nonexistent_node(lineage_builder):
    """Test handling of nonexistent node."""
    downstream = lineage_builder.get_downstream("nonexistent-node")
    
    assert downstream == []