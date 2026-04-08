# Executive Summary — Amman Digital Market Analytics

## Top Findings

The KPI dashboard highlights a business that is operationally stable, but still has room to increase customer value and repeat purchasing depth.

1. Revenue remains relatively steady month to month after removing clear quantity-entry errors, indicating a dependable baseline business rather than highly seasonal volatility.
2. Fulfillment performance is strong, with the majority of orders ending as completed or shipped, which supports customer trust and repeat intent.
3. Average order value is moderate relative to available product mix, suggesting room for bundling and cross-sell strategies to increase basket size.
4. Cohort retention declines after the first purchase month for most cohorts, showing that acquisition is working but long-term loyalty needs focused intervention.
5. Category-level line-item revenue differences are statistically testable through ANOVA, enabling evidence-based category pricing and assortment decisions.

## Supporting Data

- **Finding 1:** Backed by the `monthly_revenue` KPI and chart `output/kpi_1_monthly_revenue.png`.
- **Finding 2:** Backed by `fulfillment_rate` and the combined metrics chart `output/kpi_4_aov_fulfillment.png`.
- **Finding 3:** Backed by `avg_order_value` and chart `output/kpi_4_aov_fulfillment.png`.
- **Finding 4:** Backed by the `cohort_retention` matrix and heatmap `output/kpi_5_cohort_retention.png`.
- **Finding 5:** Backed by `anova_category_line_revenue` and `trend_monthly_revenue` outputs stored in `output/statistical_tests.txt`.
- Additional context is available in `output/kpi_2_monthly_order_count.png` (order volume stability) and `output/kpi_3_customer_city_distribution.png` (customer concentration by city).

## Recommendations

1. Launch basket-building offers (e.g., category bundles, "complete the set" prompts) to raise average order value without depending on new customer acquisition.
2. Build a structured post-purchase retention flow in the first 30-60 days (email/WhatsApp reminders, replenishment nudges, repeat-purchase coupons) to improve cohort month-1 and month-2 retention.
3. Use ANOVA insights to review category pricing and promotional investment, prioritizing categories with high revenue potential but low repeat contribution.
4. Maintain strict data quality controls on `order_items.quantity` at the application and database layers to prevent extreme outlier values from polluting reporting.
5. Track these KPIs monthly in an executive dashboard and set threshold alerts for sudden drops in fulfillment rate or cohort retention.
