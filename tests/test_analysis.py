"""Tests for the KPI dashboard analysis."""
import pandas as pd

from analysis import compute_kpis, run_statistical_tests


def _sample_data_dict():
    customers = pd.DataFrame(
        {
            "customer_id": [1, 2, 3],
            "customer_name": ["A", "B", "C"],
            "email": ["a@x.com", "b@x.com", "c@x.com"],
            "city": ["Amman", "Irbid", None],
            "registration_date": ["2024-01-01", "2024-01-10", "2024-02-10"],
        }
    )
    products = pd.DataFrame(
        {
            "product_id": [1, 2, 3],
            "product_name": ["P1", "P2", "P3"],
            "category": ["Electronics", "Books", "Sports"],
            "unit_price": [10.0, 20.0, 15.0],
        }
    )
    orders = pd.DataFrame(
        {
            "order_id": [1, 2, 3, 4],
            "customer_id": [1, 1, 2, 3],
            "order_date": ["2024-01-05", "2024-02-05", "2024-02-10", "2024-03-10"],
            "status": ["completed", "shipped", "cancelled", "completed"],
        }
    )
    order_items = pd.DataFrame(
        {
            "item_id": [1, 2, 3, 4, 5],
            "order_id": [1, 1, 2, 3, 4],
            "product_id": [1, 2, 3, 2, 1],
            "quantity": [1, 2, 1, 1, 1],
        }
    )
    return {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": order_items,
    }


def test_kpi_computation_returns_expected_keys():
    """Compute KPIs and verify the result contains all expected KPI names."""
    kpis = compute_kpis(_sample_data_dict())
    expected = {
        "monthly_revenue",
        "monthly_order_count",
        "avg_order_value",
        "fulfillment_rate",
        "city_customer_distribution",
        "cohort_retention",
    }
    assert expected.issubset(kpis.keys())


def test_statistical_test_returns_pvalue():
    """Run statistical tests and verify results include p-values."""
    results = run_statistical_tests(_sample_data_dict())
    assert len(results) >= 1
    p_values = [v.get("p_value") for v in results.values() if isinstance(v, dict)]
    assert any(isinstance(p, float) and 0.0 <= p <= 1.0 for p in p_values)


def test_kpi_data_shapes_are_non_empty():
    """Ensure time-series and cohort outputs are generated as non-empty structures."""
    kpis = compute_kpis(_sample_data_dict())
    assert not kpis["monthly_revenue"].empty
    assert not kpis["monthly_order_count"].empty
    assert hasattr(kpis["cohort_retention"], "shape")
