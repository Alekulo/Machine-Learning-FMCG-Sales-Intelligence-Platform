import os
import pandas as pd
import streamlit as st


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Sales Anomaly Detection",
    page_icon="",
    layout="wide"
)


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)


# ============================================================
# DATA PATH
# ============================================================

ANOMALY_FILE = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "ml_actions",
    "transaction_anomalies.csv"
)


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_anomalies():

    if not os.path.exists(ANOMALY_FILE):

        return pd.DataFrame()

    try:

        return pd.read_csv(
            ANOMALY_FILE,
            low_memory=False
        )

    except Exception as e:

        st.error(
            f"Unable to load anomaly file:\n\n{e}"
        )

        return pd.DataFrame()


anomalies = load_anomalies()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def find_column(df, candidates):

    if df.empty:
        return None

    normalized = {
        str(column).strip().lower(): column
        for column in df.columns
    }

    for candidate in candidates:

        key = (
            str(candidate)
            .strip()
            .lower()
        )

        if key in normalized:

            return normalized[key]

    return None


def format_ugx(value):

    try:

        return (
            f"UGX {float(value):,.0f}"
        )

    except:

        return "UGX 0"


def format_percentage(value):

    try:

        return (
            f"{float(value):,.2f}%"
        )

    except:

        return "0.00%"


# ============================================================
# HEADER
# ============================================================

st.title(
    "Sales Anomaly Detection"
)

st.caption(
    "Transaction-level AI detection of unusual sales movements requiring management attention"
)


# ============================================================
# DATA CHECK
# ============================================================

if anomalies.empty:

    st.warning(
        "No transaction anomaly data is available."
    )

    st.info(
        "Run the anomaly detection pipeline first."
    )

    st.stop()


# ============================================================
# STANDARDIZE NUMERIC COLUMNS
# ============================================================

numeric_columns = [
    "Transaction Revenue",
    "Outlet Average Transaction",
    "Variance from Outlet Average",
    "Variance %",
    "90 Day Maximum",
    "90 Day Transaction Count",
    "Anomaly Score"
]

for column in numeric_columns:

    if column in anomalies.columns:

        anomalies[column] = pd.to_numeric(
            anomalies[column],
            errors="coerce"
        ).fillna(0)


# ============================================================
# ANOMALY SUMMARY
# ============================================================

st.divider()

st.subheader(
    "Anomaly Summary"
)


total_anomalies = len(
    anomalies
)


critical_count = len(
    anomalies[
        anomalies["Severity"]
        .astype(str)
        .str.upper()
        == "CRITICAL"
    ]
) if "Severity" in anomalies.columns else 0


high_count = len(
    anomalies[
        anomalies["Severity"]
        .astype(str)
        .str.upper()
        == "HIGH"
    ]
) if "Severity" in anomalies.columns else 0


medium_count = len(
    anomalies[
        anomalies["Severity"]
        .astype(str)
        .str.upper()
        == "MEDIUM"
    ]
) if "Severity" in anomalies.columns else 0


low_count = len(
    anomalies[
        anomalies["Severity"]
        .astype(str)
        .str.upper()
        == "LOW"
    ]
) if "Severity" in anomalies.columns else 0


col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.metric(
        "Total Anomalies",
        f"{total_anomalies:,}"
    )


with col2:

    st.metric(
        "Critical",
        f"{critical_count:,}"
    )


with col3:

    st.metric(
        "High",
        f"{high_count:,}"
    )


with col4:

    st.metric(
        "Medium",
        f"{medium_count:,}"
    )


with col5:

    st.metric(
        "Low",
        f"{low_count:,}"
    )


# ============================================================
# TOP 3 TRANSACTIONS
# ============================================================

st.divider()

st.subheader(
    "Top 3 Transactions Requiring Investigation"
)


# Sort by severity first, then anomaly score

severity_order = {
    "CRITICAL": 1,
    "HIGH": 2,
    "MEDIUM": 3,
    "LOW": 4
}


top_anomalies = anomalies.copy()


if "Severity" in top_anomalies.columns:

    top_anomalies[
        "_severity_rank"
    ] = (
        top_anomalies[
            "Severity"
        ]
        .astype(str)
        .str.upper()
        .map(
            severity_order
        )
        .fillna(9)
    )

else:

    top_anomalies[
        "_severity_rank"
    ] = 9


if "Anomaly Score" in top_anomalies.columns:

    top_anomalies = (
        top_anomalies
        .sort_values(
            [
                "_severity_rank",
                "Anomaly Score"
            ],
            ascending=[
                True,
                False
            ]
        )
    )

else:

    top_anomalies = (
        top_anomalies
        .sort_values(
            "_severity_rank"
        )
    )


top_anomalies = (
    top_anomalies
    .head(3)
    .copy()
)


# ============================================================
# DISPLAY TOP 3
# ============================================================

for index, row in top_anomalies.iterrows():

    display_number = (
        list(
            top_anomalies.index
        ).index(index)
        + 1
    )

    st.markdown(
        f"### #{display_number} — "
        f"{str(row.get('Severity', 'ANOMALY')).upper()}"
    )

    col1, col2, col3 = st.columns(3)


    with col1:

        st.markdown(
            "**Transaction**"
        )

        st.write(
            str(
                row.get(
                    "Order No",
                    "N/A"
                )
            )
        )

        st.markdown(
            "**Date**"
        )

        st.write(
            str(
                row.get(
                    "Anomaly Date",
                    "N/A"
                )
            )
        )


    with col2:

        st.markdown(
            "**Outlet**"
        )

        st.write(
            str(
                row.get(
                    "Outlet",
                    "N/A"
                )
            )
        )

        st.markdown(
            "**Sales Executive**"
        )

        st.write(
            str(
                row.get(
                    "Sales Executive",
                    "N/A"
                )
            )
        )


    with col3:

        st.markdown(
            "**Anomaly Type**"
        )

        st.write(
            str(
                row.get(
                    "Anomaly Type",
                    "N/A"
                )
            )
        )

        st.markdown(
            "**Transaction Revenue**"
        )

        st.write(
            format_ugx(
                row.get(
                    "Transaction Revenue",
                    0
                )
            )
        )


    # ========================================================
    # TRANSACTION COMPARISON
    # ========================================================

    st.markdown(
        "#### Transaction Evidence"
    )

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(
            "Current Transaction",
            format_ugx(
                row.get(
                    "Transaction Revenue",
                    0
                )
            )
        )


    with col2:

        st.metric(
            "Outlet Average",
            format_ugx(
                row.get(
                    "Outlet Average Transaction",
                    0
                )
            )
        )


    with col3:

        st.metric(
            "Variance",
            format_ugx(
                row.get(
                    "Variance from Outlet Average",
                    0
                )
            )
        )


    with col4:

        st.metric(
            "Variance %",
            format_percentage(
                row.get(
                    "Variance %",
                    0
                )
            )
        )


    # ========================================================
    # WHY FLAGGED
    # ========================================================

    st.markdown(
        "#### Why Flagged"
    )

    reason = str(
        row.get(
            "Why Flagged",
            "No reasoning available."
        )
    )


    st.info(
        reason
    )


    # ========================================================
    # 90 DAY CONTEXT
    # ========================================================

    st.markdown(
        "#### 90-Day Outlet Context"
    )

    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "90-Day Maximum",
            format_ugx(
                row.get(
                    "90 Day Maximum",
                    0
                )
            )
        )


    with col2:

        st.metric(
            "90-Day Transactions",
            f"{int(row.get('90 Day Transaction Count', 0)):,}"
        )


    # ========================================================
    # RECOMMENDED ACTION
    # ========================================================

    st.markdown(
        "#### Recommended Management Action"
    )

    st.warning(
        str(
            row.get(
                "Recommended Action",
                "Review transaction details."
            )
        )
    )


    st.divider()


# ============================================================
# ALL TRANSACTION ANOMALIES
# ============================================================

st.subheader(
    "Transaction Anomaly Register"
)

st.caption(
    "Every flagged transaction is shown below for investigation and audit."
)


display_columns = [
    "Order No",
    "Anomaly Date",
    "Outlet",
    "Sales Executive",
    "Route",
    "Product",
    "Transaction Revenue",
    "Outlet Average Transaction",
    "Variance %",
    "90 Day Maximum",
    "Severity",
    "Anomaly Type",
    "Why Flagged",
    "Recommended Action"
]


display_columns = [
    column
    for column in display_columns
    if column in anomalies.columns
]


display_table = (
    anomalies[
        display_columns
    ]
    .copy()
)


# ============================================================
# FORMAT TABLE
# ============================================================

for column in [
    "Transaction Revenue",
    "Outlet Average Transaction",
    "90 Day Maximum"
]:

    if column in display_table.columns:

        display_table[column] = (
            display_table[column]
            .apply(
                format_ugx
            )
        )


if "Variance %" in display_table.columns:

    display_table[
        "Variance %"
    ] = (
        display_table[
            "Variance %"
        ]
        .apply(
            format_percentage
        )
    )


st.dataframe(
    display_table,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# REFRESH
# ============================================================

st.divider()

if st.button(
    "Refresh Anomaly Intelligence"
):

    st.cache_data.clear()

    st.rerun()