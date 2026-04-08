"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics

Extract data from PostgreSQL, compute KPIs, run statistical tests,
and create visualizations for the executive summary.

Usage:
    python analysis.py
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine


def connect_db():
    """Create a SQLAlchemy engine connected to the amman_market database.

    Returns:
        engine: SQLAlchemy engine instance

    Notes:
        Use DATABASE_URL environment variable if set, otherwise default to:
        postgresql://postgres:postgres@localhost:5432/amman_market
    """
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/amman_market",
    )
    return create_engine(database_url)


def extract_data(engine):
    """Extract all required tables from the database into DataFrames.

    Args:
        engine: SQLAlchemy engine connected to amman_market

    Returns:
        dict: mapping of table names to DataFrames
              (e.g., {"customers": df, "products": df, "orders": df, "order_items": df})
    """
    return {
        "customers": pd.read_sql("SELECT * FROM customers", engine),
        "products": pd.read_sql("SELECT * FROM products", engine),
        "orders": pd.read_sql("SELECT * FROM orders", engine),
        "order_items": pd.read_sql("SELECT * FROM order_items", engine),
    }


def compute_kpis(data_dict):
    """Compute the 5 KPIs defined in kpi_framework.md.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of KPI names to their computed values (or DataFrames
              for time-series / cohort KPIs)

    Notes:
        At least 2 KPIs should be time-based and 1 should be cohort-based.
    """
    customers = data_dict["customers"].copy()
    products = data_dict["products"].copy()
    orders = data_dict["orders"].copy()
    order_items = data_dict["order_items"].copy()

    orders["order_date"] = pd.to_datetime(orders["order_date"])
    valid_orders = orders[orders["status"] != "cancelled"].copy()

    clean_items = order_items[order_items["quantity"] <= 100].copy()

    line_items = (
        clean_items.merge(products, on="product_id", how="left")
        .assign(line_revenue=lambda d: d["quantity"] * d["unit_price"])
    )
    order_revenue = (
        line_items.groupby("order_id", as_index=False)["line_revenue"]
        .sum()
        .rename(columns={"line_revenue": "order_value"})
    )
    valid_orders = valid_orders.merge(order_revenue, on="order_id", how="left")
    valid_orders["order_value"] = valid_orders["order_value"].fillna(0.0)

    monthly_revenue = (
        valid_orders.assign(month=valid_orders["order_date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)["order_value"]
        .sum()
        .sort_values("month")
    )

    monthly_order_count = (
        valid_orders.assign(month=valid_orders["order_date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)["order_id"]
        .nunique()
        .rename(columns={"order_id": "order_count"})
        .sort_values("month")
    )

    completed_or_shipped = orders[orders["status"].isin(["completed", "shipped"])]
    fulfillment_rate = (
        len(completed_or_shipped) / len(orders) * 100 if len(orders) else 0.0
    )

    aov = valid_orders["order_value"].mean() if len(valid_orders) else 0.0

    city_counts = (
        customers.assign(city=customers["city"].fillna("Unknown"))
        .groupby("city", as_index=False)["customer_id"]
        .count()
        .rename(columns={"customer_id": "customer_count"})
        .sort_values("customer_count", ascending=False)
    )

    first_orders = (
        valid_orders.sort_values("order_date")
        .groupby("customer_id", as_index=False)
        .first()[["customer_id", "order_date"]]
    )
    first_orders["cohort_month"] = first_orders["order_date"].dt.to_period("M")

    cohort_activity = valid_orders[["customer_id", "order_date"]].copy()
    cohort_activity["activity_month"] = cohort_activity["order_date"].dt.to_period("M")

    cohort_df = cohort_activity.merge(
        first_orders[["customer_id", "cohort_month"]],
        on="customer_id",
        how="left",
    )
    cohort_df["cohort_index"] = (
        (cohort_df["activity_month"] - cohort_df["cohort_month"]).apply(lambda x: x.n)
    )
    cohort_sizes = cohort_df.groupby("cohort_month")["customer_id"].nunique()
    cohort_pivot = cohort_df.pivot_table(
        index="cohort_month",
        columns="cohort_index",
        values="customer_id",
        aggfunc="nunique",
    )
    cohort_retention = cohort_pivot.divide(cohort_sizes, axis=0).fillna(0.0) * 100
    cohort_retention.index = cohort_retention.index.astype(str)
    cohort_retention.columns = [int(c) for c in cohort_retention.columns]

    return {
        "monthly_revenue": monthly_revenue,
        "monthly_order_count": monthly_order_count,
        "avg_order_value": float(aov),
        "fulfillment_rate": float(fulfillment_rate),
        "city_customer_distribution": city_counts,
        "cohort_retention": cohort_retention,
    }


def run_statistical_tests(data_dict):
    """Run hypothesis tests to validate patterns in the data.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of test names to results (test statistic, p-value,
              interpretation)

    Notes:
        Run at least one test. Consider:
        - Does average order value differ across product categories?
        - Is there a significant trend in monthly revenue?
        - Do customer cities differ in purchasing behavior?
    """
    products = data_dict["products"].copy()
    orders = data_dict["orders"].copy()
    order_items = data_dict["order_items"].copy()

    orders["order_date"] = pd.to_datetime(orders["order_date"])
    valid_orders = orders[orders["status"] != "cancelled"][["order_id", "order_date"]]
    clean_items = order_items[order_items["quantity"] <= 100]

    merged = (
        clean_items.merge(valid_orders, on="order_id", how="inner")
        .merge(products[["product_id", "category", "unit_price"]], on="product_id", how="left")
        .assign(line_revenue=lambda d: d["quantity"] * d["unit_price"])
    )

    cat_groups = []
    for _, group in merged.groupby("category"):
        if len(group) > 1:
            cat_groups.append(group["line_revenue"].values)

    if len(cat_groups) >= 2:
        anova_stat, anova_p = stats.f_oneway(*cat_groups)
    else:
        anova_stat, anova_p = float("nan"), float("nan")

    monthly_rev = (
        merged.assign(month=merged["order_date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)["line_revenue"]
        .sum()
        .sort_values("month")
    )
    x = list(range(len(monthly_rev)))
    y = monthly_rev["line_revenue"].values
    if len(x) > 1:
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
    else:
        slope, intercept, r_value, p_value, std_err = (
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
        )

    return {
        "anova_category_line_revenue": {
            "test_statistic": float(anova_stat),
            "p_value": float(anova_p),
            "interpretation": (
                "Reject H0: average line-item revenue differs by category."
                if pd.notna(anova_p) and anova_p < 0.05
                else "Fail to reject H0: no significant difference by category."
            ),
        },
        "trend_monthly_revenue": {
            "slope": float(slope),
            "intercept": float(intercept),
            "r_squared": float(r_value**2) if pd.notna(r_value) else float("nan"),
            "p_value": float(p_value),
            "std_err": float(std_err),
            "interpretation": (
                "Significant linear monthly revenue trend detected."
                if pd.notna(p_value) and p_value < 0.05
                else "No significant linear monthly revenue trend detected."
            ),
        },
    }


def create_visualizations(kpi_results, stat_results):
    """Create publication-quality charts for all 5 KPIs.

    Args:
        kpi_results: dict from compute_kpis()
        stat_results: dict from run_statistical_tests()

    Returns:
        None

    Side effects:
        Saves at least 5 PNG files to the output/ directory.
        Each chart should have a descriptive title stating the finding,
        proper axis labels, and annotations where appropriate.
    """
    sns.set_theme(style="whitegrid")

    monthly_revenue = kpi_results["monthly_revenue"]
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=monthly_revenue, x="month", y="order_value", marker="o")
    plt.xticks(rotation=45, ha="right")
    plt.title("Monthly Revenue Trend After Removing Extreme Quantity Outliers")
    plt.xlabel("Month")
    plt.ylabel("Revenue (JOD)")
    plt.tight_layout()
    plt.savefig("output/kpi_1_monthly_revenue.png", dpi=150)
    plt.close()

    monthly_order_count = kpi_results["monthly_order_count"]
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=monthly_order_count, x="month", y="order_count", marker="o", color="teal")
    plt.xticks(rotation=45, ha="right")
    plt.title("Monthly Valid Order Volume Is Stable Across the Period")
    plt.xlabel("Month")
    plt.ylabel("Order Count")
    plt.tight_layout()
    plt.savefig("output/kpi_2_monthly_order_count.png", dpi=150)
    plt.close()

    city_dist = kpi_results["city_customer_distribution"]
    plt.figure(figsize=(9, 5))
    sns.barplot(data=city_dist, x="city", y="customer_count", hue="city", legend=False, palette="viridis")
    plt.title("Customer Base Is Concentrated in Amman and Key Secondary Cities")
    plt.xlabel("City")
    plt.ylabel("Registered Customers")
    plt.tight_layout()
    plt.savefig("output/kpi_3_customer_city_distribution.png", dpi=150)
    plt.close()

    value_df = pd.DataFrame(
        {
            "metric": ["Average Order Value (JOD)", "Fulfillment Rate (%)"],
            "value": [kpi_results["avg_order_value"], kpi_results["fulfillment_rate"]],
        }
    )
    plt.figure(figsize=(8, 5))
    sns.barplot(data=value_df, x="metric", y="value", hue="metric", legend=False, palette="magma")
    plt.title("Order Quality: Strong Fulfillment with Moderate Basket Size")
    plt.xlabel("")
    plt.ylabel("Value")
    plt.tight_layout()
    plt.savefig("output/kpi_4_aov_fulfillment.png", dpi=150)
    plt.close()

    cohort = kpi_results["cohort_retention"]
    plt.figure(figsize=(10, 6))
    sns.heatmap(cohort, annot=False, cmap="Blues", cbar_kws={"label": "Retention %"})
    plt.title("Cohort Retention Declines After First Purchase Month")
    plt.xlabel("Months Since First Purchase")
    plt.ylabel("Cohort Month")
    plt.tight_layout()
    plt.savefig("output/kpi_5_cohort_retention.png", dpi=150)
    plt.close()

    with open("output/statistical_tests.txt", "w", encoding="utf-8") as f:
        for name, result in stat_results.items():
            f.write(f"{name}\n{result}\n\n")


def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    engine = connect_db()
    data = extract_data(engine)
    kpis = compute_kpis(data)
    stat_results = run_statistical_tests(data)
    create_visualizations(kpis, stat_results)

    print("KPI Summary")
    print(f"- Average Order Value (JOD): {kpis['avg_order_value']:.2f}")
    print(f"- Fulfillment Rate (%): {kpis['fulfillment_rate']:.2f}")
    print(f"- Monthly Revenue rows: {len(kpis['monthly_revenue'])}")
    print(f"- Monthly Order Count rows: {len(kpis['monthly_order_count'])}")
    print(f"- Cohort Retention shape: {kpis['cohort_retention'].shape}")
    print("\nStatistical Tests")
    for test_name, result in stat_results.items():
        print(f"- {test_name}: p-value={result.get('p_value', float('nan')):.4f}")


if __name__ == "__main__":
    main()
