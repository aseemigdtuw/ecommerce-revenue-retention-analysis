import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
orders = pd.read_csv(ROOT / "data" / "orders.csv", parse_dates=["order_date"])
customers = pd.read_csv(ROOT / "data" / "customers.csv", parse_dates=["signup_date"])
df = orders.merge(customers, on="customer_id", how="left")

# Data quality checks
assert df["order_id"].is_unique, "Duplicate order IDs found"
assert df["customer_segment"].notna().all(), "Unmatched customer records"
df["month"] = df["order_date"].dt.to_period("M").astype(str)
valid = df[df["order_status"] != "Cancelled"].copy()

# KPI summary
total_orders = len(valid)
net_revenue = valid["net_revenue"].sum()
aov = valid["net_revenue"].mean()
return_rate = (valid["order_status"].eq("Returned").mean()) * 100
repeat_customers = valid.groupby("customer_id")["order_id"].nunique().gt(1).sum()
repeat_rate = repeat_customers / valid["customer_id"].nunique() * 100

print("BUSINESS KPI SUMMARY")
print(f"Completed/returned orders: {total_orders:,}")
print(f"Net revenue: ₹{net_revenue:,.0f}")
print(f"Average order value: ₹{aov:,.0f}")
print(f"Return rate: {return_rate:.1f}%")
print(f"Repeat customer rate: {repeat_rate:.1f}%")

# Monthly revenue trend
monthly = valid.groupby("month", as_index=False)["net_revenue"].sum()
monthly.to_csv(ROOT / "monthly_revenue.csv", index=False)
plt.figure(figsize=(10,5))
plt.plot(monthly["month"], monthly["net_revenue"], marker="o")
plt.xticks(rotation=45, ha="right")
plt.title("Monthly Net Revenue")
plt.ylabel("Revenue (₹)")
plt.tight_layout()
plt.savefig(ROOT / "monthly_revenue.png", dpi=150)
plt.close()

# Category performance
category = valid.groupby("category").agg(
    orders=("order_id","count"),
    revenue=("net_revenue","sum"),
    return_rate=("order_status", lambda s: s.eq("Returned").mean()*100)
).sort_values("revenue", ascending=False)
category.to_csv(ROOT / "category_performance.csv")

# Channel efficiency
channel = valid.groupby("acquisition_channel").agg(
    orders=("order_id","count"),
    revenue=("net_revenue","sum"),
    avg_order_value=("net_revenue","mean")
).sort_values("revenue", ascending=False)
channel.to_csv(ROOT / "channel_performance.csv")

# Customer-level repeat purchase analysis
customer_metrics = valid.groupby("customer_id").agg(
    orders=("order_id","nunique"),
    revenue=("net_revenue","sum"),
    last_order=("order_date","max")
).reset_index()
customer_metrics["repeat_customer"] = customer_metrics["orders"] > 1
customer_metrics.to_csv(ROOT / "customer_metrics.csv", index=False)

print("\\nSaved monthly_revenue.csv, category_performance.csv, channel_performance.csv,")
print("customer_metrics.csv and monthly_revenue.png")
