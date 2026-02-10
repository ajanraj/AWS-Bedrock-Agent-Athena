from __future__ import annotations

from pathlib import Path

import pandas as pd


CUSTOMER_COLUMNS = ["customerid", "firstname", "lastname", "fullname"]
ORDER_COLUMNS = [
    "salesorderid",
    "salesorderdetailid",
    "orderdate",
    "duedate",
    "shipdate",
    "employeeid",
    "customerid",
    "subtotal",
    "taxamt",
    "freight",
    "totaldue",
    "productid",
    "orderqty",
    "unitprice",
    "unitpricediscount",
    "linetotal",
]


def load_data(repo_root: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    customers_path = repo_root / "data" / "customers" / "customers.csv"
    orders_path = repo_root / "data" / "orders" / "orders.csv"

    customers_df = pd.read_csv(customers_path, names=CUSTOMER_COLUMNS)
    orders_df = pd.read_csv(orders_path, names=ORDER_COLUMNS)
    return customers_df, orders_df


def summarize(customers_df: pd.DataFrame, orders_df: pd.DataFrame) -> dict[str, float | int]:
    unique_orders = orders_df[["salesorderid", "customerid", "totaldue"]].drop_duplicates(
        subset=["salesorderid"]
    )

    total_customers = int(customers_df["customerid"].nunique())
    total_orders = int(unique_orders["salesorderid"].nunique())
    total_order_lines = int(orders_df.shape[0])
    customers_with_orders = int(unique_orders["customerid"].nunique())
    customers_without_orders = total_customers - customers_with_orders
    total_revenue = float(unique_orders["totaldue"].sum())
    avg_order_value = float(unique_orders["totaldue"].mean())
    avg_orders_per_customer = float(total_orders / total_customers)

    return {
        "total_customers": total_customers,
        "total_orders": total_orders,
        "total_order_lines": total_order_lines,
        "customers_with_orders": customers_with_orders,
        "customers_without_orders": customers_without_orders,
        "total_revenue": total_revenue,
        "avg_order_value": avg_order_value,
        "avg_orders_per_customer": avg_orders_per_customer,
    }


def top_customers(unique_orders: pd.DataFrame) -> pd.DataFrame:
    top_customers_df = (
        unique_orders.groupby("customerid", as_index=False)
        .agg(order_count=("salesorderid", "nunique"), total_spend=("totaldue", "sum"))
        .sort_values(by=["order_count", "total_spend"], ascending=[False, False])
        .head(5)
    )
    return top_customers_df


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    customers_df, orders_df = load_data(repo_root)

    unique_orders = orders_df[["salesorderid", "customerid", "totaldue"]].drop_duplicates(
        subset=["salesorderid"]
    )
    stats = summarize(customers_df, orders_df)
    top_customers_df = top_customers(unique_orders)

    print("Customer and Order Stats")
    print("-" * 24)
    print(f"Total customers:           {stats['total_customers']}")
    print(f"Total orders:              {stats['total_orders']}")
    print(f"Total order lines:         {stats['total_order_lines']}")
    print(f"Customers with orders:     {stats['customers_with_orders']}")
    print(f"Customers without orders:  {stats['customers_without_orders']}")
    print(f"Total revenue:             ${stats['total_revenue']:,.2f}")
    print(f"Average order value:       ${stats['avg_order_value']:,.2f}")
    print(f"Average orders/customer:   {stats['avg_orders_per_customer']:.2f}")

    print("\nTop 5 customers by order count")
    print("-" * 32)
    print(top_customers_df.to_string(index=False))


if __name__ == "__main__":
    main()
