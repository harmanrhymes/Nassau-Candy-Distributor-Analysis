import pandas as pd

from src.data_cleaning import load_reference, product_factory_resolved


def test_reference_tables_well_formed():
    factories, mapping = load_reference()
    assert len(factories) == 5 and factories.factory.is_unique
    assert len(mapping) == 15 and mapping.product_name.is_unique
    assert set(mapping.factory) <= set(factories.factory)


def test_join_preserves_rows_and_totals(real):
    assert len(real) == 10194
    assert real["factory"].notna().all()
    assert round(real["sales"].sum(), 2) == 141783.63


def test_one_factory_per_product(real):
    assert product_factory_resolved(real)["product_id"].is_unique
    assert (real.groupby("product_id")["factory"].nunique() == 1).all()


def test_classification_conflict_flagged(real):
    c = real[real["division_conflict"]]
    assert set(c["product_name"]) == {"Fizzy Lifting Drinks"}
    assert set(c["division"]) == {"Sugar"} and set(c["reference_division"]) == {"Other"}
