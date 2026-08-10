import streamlit as st
import pandas as pd
import numpy as np


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Actual Sales Dashboard",
    layout="wide"
)


# ============================================================
# CHECK DATA
# ============================================================

if "sales_data" not in st.session_state:

    st.warning(
        "Please upload the FMCG sales CSV from the main dashboard."
    )

    st.stop()


sales = st.session_state.sales_data.copy()


# ============================================================
# TITLE
# ============================================================

st.title(
    "Actual Sales Performance"
)

st.caption(
    "Descriptive analysis of FMCG van sales performance"
)


# ============================================================
# FILTERS
# ============================================================

st.sidebar.header(
    "Sales Filters"
)


# ------------------------------------------------------------
# Date Filter
# ------------------------------------------------------------

if "order_date" in sales.columns:

    valid_dates = sales[
        "order_date"
    ].dropna()

    if not valid_dates.empty:

        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        selected_dates = st.sidebar.date_input(
            "Order Date",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if isinstance(
            selected_dates,
            tuple
        ) and len(selected_dates) == 2:

            start_date = pd.Timestamp(
                selected_dates[0]
            )

            end_date = (
                pd.Timestamp(
                    selected_dates[1]
                )
                + pd.Timedelta(days=1)
            )

            sales = sales[
                (sales["order_date"] >= start_date)
                &
                (sales["order_date"] < end_date)
            ]


# ------------------------------------------------------------
# Route Filter
# ------------------------------------------------------------

if "route" in sales.columns:

    routes = sorted(
        sales["route"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_routes = st.sidebar.multiselect(
        "Route",
        routes
    )

    if selected_routes:

        sales = sales[
            sales["route"].isin(
                selected_routes
            )
        ]


# ------------------------------------------------------------
# Executive Filter
# ------------------------------------------------------------

if "sales_executive" in sales.columns:

    executives = sorted(
        sales["sales_executive"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_executives = st.sidebar.multiselect(
        "Sales Executive",
        executives
    )

    if selected_executives:

        sales = sales[
            sales["sales_executive"].isin(
                selected_executives
            )
        ]


# ------------------------------------------------------------
# Outlet Filter
# ------------------------------------------------------------

if "outlet" in sales.columns:

    outlets = sorted(
        sales["outlet"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_outlets = st.sidebar.multiselect(
        "Outlet",
        outlets
    )

    if selected_outlets:

        sales = sales[
            sales["outlet"].isin(
                selected_outlets
            )
        ]


# ============================================================
# EMPTY DATA CHECK
# ============================================================

if sales.empty:

    st.warning(
        "No sales records match the selected filters."
    )

    st.stop()


# ============================================================
# CORE METRICS
# ============================================================

revenue = sales["revenue"].sum()

orders = sales["order_no"].nunique()

units = sales["units"].sum()

std_units = sales["std_units"].sum()

super_units = sales["super_units"].sum()

outlets = sales["outlet"].nunique()

routes = sales["route"].nunique()

executives = sales[
    "sales_executive"
].nunique()

products = sales[
    "product"
].nunique()

average_order_value = (
    revenue / orders
    if orders > 0
    else 0
)


# ============================================================
# KPI ROW 1
# ============================================================

st.subheader(
    "Sales Performance"
)

k1, k2, k3, k4 = st.columns(4)


with k1:

    st.metric(
        "Revenue",
        f"UGX {revenue:,.0f}"
    )


with k2:

    st.metric(
        "Transaction Volume",
        f"{orders:,}"
    )


with k3:

    st.metric(
        "Units Sold",
        f"{units:,.0f}"
    )


with k4:

    st.metric(
        "Average Order Value",
        f"UGX {average_order_value:,.0f}"
    )


# ============================================================
# KPI ROW 2
# ============================================================

k5, k6, k7, k8 = st.columns(4)


with k5:

    st.metric(
        "Active Outlets",
        f"{outlets:,}"
    )


with k6:

    st.metric(
        "Active Routes",
        f"{routes:,}"
    )


with k7:

    st.metric(
        "Sales Executives",
        f"{executives:,}"
    )


with k8:

    st.metric(
        "Products",
        f"{products:,}"
    )


# ============================================================
# REVENUE TREND
# ============================================================

st.subheader(
    "Revenue Trend"
)

if not sales[
    "order_date"
].dropna().empty:

    daily_revenue = (
        sales
        .dropna(
            subset=["order_date"]
        )
        .groupby(
            "order_date"
        )["revenue"]
        .sum()
        .sort_index()
    )

    st.line_chart(
        daily_revenue,
        use_container_width=True
    )


# ============================================================
# ROUTE ANALYSIS
# ============================================================

st.subheader(
    "Route Intelligence"
)

route1, route2 = st.columns(2)


# ------------------------------------------------------------
# Top Routes Revenue
# ------------------------------------------------------------

with route1:

    st.subheader(
        "Top 10 Routes by Revenue"
    )

    route_revenue = (
        sales
        .groupby("route")["revenue"]
        .sum()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        route_revenue,
        horizontal=True,
        use_container_width=True
    )


# ------------------------------------------------------------
# Top Routes Transactions
# ------------------------------------------------------------

with route2:

    st.subheader(
        "Top 10 Routes by Transaction Volume"
    )

    route_transactions = (
        sales
        .groupby("route")["order_no"]
        .nunique()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        route_transactions,
        horizontal=True,
        use_container_width=True
    )


# ============================================================
# OUTLET ANALYSIS
# ============================================================

st.subheader(
    "Outlet Intelligence"
)

outlet1, outlet2 = st.columns(2)


# ------------------------------------------------------------
# Top Outlets Revenue
# ------------------------------------------------------------

with outlet1:

    st.subheader(
        "Top 10 Outlets by Revenue"
    )

    outlet_revenue = (
        sales
        .groupby("outlet")["revenue"]
        .sum()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        outlet_revenue,
        horizontal=True,
        use_container_width=True
    )


# ------------------------------------------------------------
# Outlet Transaction Volume
# ------------------------------------------------------------

with outlet2:

    st.subheader(
        "Top 10 Outlets by Transaction Volume"
    )

    outlet_transactions = (
        sales
        .groupby("outlet")["order_no"]
        .nunique()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        outlet_transactions,
        horizontal=True,
        use_container_width=True
    )


# ============================================================
# SALES EXECUTIVE ANALYSIS
# ============================================================

st.subheader(
    "Sales Executive Intelligence"
)

executive1, executive2 = st.columns(2)


# ------------------------------------------------------------
# Executive Revenue
# ------------------------------------------------------------

with executive1:

    st.subheader(
        "Top 10 Sales Executives by Revenue"
    )

    executive_revenue = (
        sales
        .groupby(
            "sales_executive"
        )["revenue"]
        .sum()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        executive_revenue,
        horizontal=True,
        use_container_width=True
    )


# ------------------------------------------------------------
# Executive Transactions
# ------------------------------------------------------------

with executive2:

    st.subheader(
        "Top 10 Sales Executives by Transaction Volume"
    )

    executive_transactions = (
        sales
        .groupby(
            "sales_executive"
        )["order_no"]
        .nunique()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        executive_transactions,
        horizontal=True,
        use_container_width=True
    )


# ============================================================
# PRODUCT ANALYSIS
# ============================================================

st.subheader(
    "Product Intelligence"
)

product1, product2 = st.columns(2)


# ------------------------------------------------------------
# Product Revenue
# ------------------------------------------------------------

with product1:

    st.subheader(
        "Top 10 Products by Revenue"
    )

    product_revenue = (
        sales
        .groupby("product")["revenue"]
        .sum()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        product_revenue,
        horizontal=True,
        use_container_width=True
    )


# ------------------------------------------------------------
# Product Volume
# ------------------------------------------------------------

with product2:

    st.subheader(
        "Top 10 Products by Units Sold"
    )

    product_units = (
        sales
        .groupby("product")["units"]
        .sum()
        .sort_values(
            ascending=False
        )
        .head(10)
        .sort_values()
    )

    st.bar_chart(
        product_units,
        horizontal=True,
        use_container_width=True
    )


# ============================================================
# PRODUCT CONTRIBUTION
# ============================================================

st.subheader(
    "Product Revenue Contribution"
)

product_table = (
    sales
    .groupby("product")
    .agg(
        Revenue=("revenue", "sum"),
        Units=("units", "sum"),
        Transactions=("order_no", "nunique")
    )
    .sort_values(
        "Revenue",
        ascending=False
    )
    .head(20)
    .reset_index()
)

if revenue > 0:

    product_table[
        "Revenue Contribution %"
    ] = (
        product_table["Revenue"]
        / revenue
        * 100
    )

st.dataframe(
    product_table.style.format(
        {
            "Revenue": "UGX {:,.0f}",
            "Units": "{:,.0f}",
            "Transactions": "{:,.0f}",
            "Revenue Contribution %": "{:.2f}%"
        }
    ),
    use_container_width=True,
    hide_index=True
)


# ============================================================
# ROUTE PERFORMANCE TABLE
# ============================================================

st.subheader(
    "Route Performance Summary"
)

route_table = (
    sales
    .groupby("route")
    .agg(
        Revenue=("revenue", "sum"),
        Transactions=("order_no", "nunique"),
        Units=("units", "sum"),
        Outlets=("outlet", "nunique"),
        Executives=("sales_executive", "nunique")
    )
    .sort_values(
        "Revenue",
        ascending=False
    )
    .reset_index()
)

route_table[
    "Average Order Value"
] = np.where(
    route_table["Transactions"] > 0,
    route_table["Revenue"]
    / route_table["Transactions"],
    0
)

st.dataframe(
    route_table.style.format(
        {
            "Revenue": "UGX {:,.0f}",
            "Transactions": "{:,.0f}",
            "Units": "{:,.0f}",
            "Outlets": "{:,.0f}",
            "Executives": "{:,.0f}",
            "Average Order Value": "UGX {:,.0f}"
        }
    ),
    use_container_width=True,
    hide_index=True
)


# ============================================================
# EXECUTIVE PERFORMANCE TABLE
# ============================================================

st.subheader(
    "Sales Executive Performance Summary"
)

executive_table = (
    sales
    .groupby("sales_executive")
    .agg(
        Revenue=("revenue", "sum"),
        Transactions=("order_no", "nunique"),
        Units=("units", "sum"),
        Outlets=("outlet", "nunique"),
        Routes=("route", "nunique"),
        Products=("product", "nunique")
    )
    .sort_values(
        "Revenue",
        ascending=False
    )
    .reset_index()
)

executive_table[
    "Average Order Value"
] = np.where(
    executive_table["Transactions"] > 0,
    executive_table["Revenue"]
    / executive_table["Transactions"],
    0
)

st.dataframe(
    executive_table.style.format(
        {
            "Revenue": "UGX {:,.0f}",
            "Transactions": "{:,.0f}",
            "Units": "{:,.0f}",
            "Outlets": "{:,.0f}",
            "Routes": "{:,.0f}",
            "Products": "{:,.0f}",
            "Average Order Value": "UGX {:,.0f}"
        }
    ),
    use_container_width=True,
    hide_index=True
)


# ============================================================
# DATA QUALITY
# ============================================================

st.subheader(
    "Data Quality"
)

q1, q2, q3, q4 = st.columns(4)


with q1:

    st.metric(
        "Sales Records",
        f"{len(sales):,}"
    )


with q2:

    st.metric(
        "Missing Dates",
        f"{sales['order_date'].isna().sum():,}"
    )


with q3:

    st.metric(
        "Zero Revenue Records",
        f"{(sales['revenue'] <= 0).sum():,}"
    )


with q4:

    st.metric(
        "Zero Unit Records",
        f"{(sales['units'] <= 0).sum():,}"
    )