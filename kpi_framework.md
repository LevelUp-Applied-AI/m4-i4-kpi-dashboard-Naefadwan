# KPI Framework — Amman Digital Market

Define 5 KPIs for the Amman Digital Market. At least 2 must be time-based and 1 must be cohort-based.

---

## KPI 1

- **Name:** Monthly Revenue (Outlier-Adjusted)
- **Definition:** Total monthly revenue generated from non-cancelled orders after removing quantity-entry outliers (`quantity > 100`) from line items.
- **Formula:** `SUM(quantity * unit_price)` by month, where `orders.status != 'cancelled'` and `order_items.quantity <= 100`
- **Data Source (tables/columns):** `orders(order_id, order_date, status)`, `order_items(order_id, product_id, quantity)`, `products(product_id, unit_price)`
- **Baseline Value:** Calculated dynamically in `analysis.py` and exported to `kpi_1_monthly_revenue.png`
- **Interpretation:** Tracks top-line performance over time while preventing a few data entry errors from distorting decision-making.

---

## KPI 2

- **Name:** Monthly Valid Order Count
- **Definition:** Number of unique non-cancelled orders per month.
- **Formula:** `COUNT(DISTINCT order_id)` by month where `status != 'cancelled'`
- **Data Source (tables/columns):** `orders(order_id, order_date, status)`
- **Baseline Value:** Computed from full order history in `analysis.py` and visualized in `kpi_2_monthly_order_count.png`
- **Interpretation:** Measures demand volume and supports planning for operations, staffing, and fulfillment capacity.

---

## KPI 3

- **Name:** Average Order Value (AOV)
- **Definition:** Mean basket value per non-cancelled order after outlier filtering.
- **Formula:** `AVG(order_value)` where `order_value = SUM(quantity * unit_price)` per order
- **Data Source (tables/columns):** `orders`, `order_items`, `products`
- **Baseline Value:** Computed numeric value printed by `analysis.py` and summarized in `EXECUTIVE_SUMMARY.md`
- **Interpretation:** Indicates monetization quality and whether customers are purchasing low-value or high-value baskets.

---

## KPI 4

- **Name:** Fulfillment Rate
- **Definition:** Share of total orders that progress to either `completed` or `shipped` status.
- **Formula:** `(COUNT(status IN ['completed', 'shipped']) / COUNT(all orders)) * 100`
- **Data Source (tables/columns):** `orders(order_id, status)`
- **Baseline Value:** Calculated as a percentage and plotted jointly with AOV in `kpi_4_aov_fulfillment.png`
- **Interpretation:** Signals operational reliability and customer experience quality across the order lifecycle.

---

## KPI 5

- **Name:** Cohort Retention Rate (Monthly)
- **Definition:** Percentage of customers in each first-purchase month (cohort) who return in subsequent months.
- **Formula:** `retention(cohort, n) = active_customers_in_month_n / cohort_size * 100`
- **Data Source (tables/columns):** `orders(customer_id, order_date, status)`
- **Baseline Value:** Full retention matrix generated as `cohort_retention` DataFrame and visualized in `kpi_5_cohort_retention.png`
- **Interpretation:** Reveals post-acquisition loyalty, helps evaluate lifecycle health, and supports CRM campaign timing.
