import os
import sys
import streamlit as st
import pandas as pd
import numpy as np


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Smart FMCG Van Sales Intelligence",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def clean_column_name(column):
    """
    Standardise CSV column names.
    """

    column = str(column).strip()
    column = column.replace("\xa0", " ")
    column = " ".join(column.split())

    return column


def read_sales_csv(uploaded_file):
    """
    Read CSV using multiple encodings.
    Handles files exported from Excel/ERP systems.
    """

    encodings = [
        "utf-8-sig",
        "cp1252",
        "latin1"
    ]

    last_error = None

    for encoding in encodings:

        try:

            uploaded_file.seek(0)

            df = pd.read_csv(
                uploaded_file,
                encoding=encoding,
                low_memory=False
            )

            return df

        except UnicodeDecodeError as error:

            last_error = error

        except Exception as error:

            last_error = error

    raise last_error


def find_column(df, possible_names):
    """
    Find a column using several possible names.
    """

    columns = {
        clean_column_name(col).lower(): col
        for col in df.columns
    }

    for name in possible_names:

        key = clean_column_name(name).lower()

        if key in columns:
            return columns[key]

    return None


def to_numeric_series(series):
    """
    Convert values such as:
    24,000.00
    UGX 24,000
    24000
    into numeric values.
    """

    return pd.to_numeric(
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("UGX", "", regex=False)
        .str.replace(" ", "", regex=False)
        .replace(
            ["", "nan", "None", "NaN"],
            np.nan
        ),
        errors="coerce"
    ).fillna(0)


# ============================================================
# PREPARE SALES DATA
# ============================================================

def prepare_sales_data(df):
    """
    Convert the uploaded FMCG ERP CSV into the
    standard structure expected by the dashboards.
    """

    df = df.copy()

    # --------------------------------------------------------
    # Clean original column names
    # --------------------------------------------------------

    df.columns = [
        clean_column_name(col)
        for col in df.columns
    ]

    # --------------------------------------------------------
    # Identify source columns
    # --------------------------------------------------------

    mapping = {

        "order_no": [
            "Order No",
            "Order Number"
        ],

        "order_date": [
            "Order Date",
            "OrderDate"
        ],

        "sales_executive": [
            "User",
            "Sales Executive",
            "Sales Executive Name"
        ],

        "route": [
            "Route",
            "Route Name"
        ],

        "outlet": [
            "Outlets Name",
            "Outlet",
            "Outlet Name"
        ],

        "product": [
            "Product",
            "Product Name"
        ],

        "revenue": [
            "Net Value",
            "Sale Value",
            "Net Value Tax Inclusive",
            "Sale Value (Dispatch)"
        ],

        "units": [
            "Qty ( Unit )",
            "Qty (Unit)",
            "Qty ( Unit)",
            "Qty Unit",
            "Quantity"
        ],

        "std_units": [
            "Qty ( StdUnit )",
            "Qty (StdUnit)",
            "Qty ( StdUnit)"
        ],

        "super_units": [
            "Qty ( SuperUnit )",
            "Qty (SuperUnit)",
            "Qty ( SuperUnit)"
        ]
    }

    # --------------------------------------------------------
    # Create standard columns
    # --------------------------------------------------------

    for standard_name, possible_names in mapping.items():

        source_column = find_column(
            df,
            possible_names
        )

        if source_column is not None:

            df[standard_name] = df[source_column]

        else:

            if standard_name == "order_date":

                df[standard_name] = pd.NaT

            elif standard_name in [
                "revenue",
                "units",
                "std_units",
                "super_units"
            ]:

                df[standard_name] = 0

            else:

                df[standard_name] = "Unknown"

    # --------------------------------------------------------
    # Convert numeric fields
    # --------------------------------------------------------

    numeric_columns = [
        "revenue",
        "units",
        "std_units",
        "super_units"
    ]

    for column in numeric_columns:

        df[column] = to_numeric_series(
            df[column]
        )

    # --------------------------------------------------------
    # Convert dates
    # --------------------------------------------------------

    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    # --------------------------------------------------------
    # Convert identifiers to text
    # --------------------------------------------------------

    text_columns = [
        "order_no",
        "sales_executive",
        "route",
        "outlet",
        "product"
    ]

    for column in text_columns:

        df[column] = (
            df[column]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

    return df


# ============================================================
# LOAD PREDICTION OUTPUT
# ============================================================

def load_prediction_output():
    """
    Attempt to load forecast/prediction output.
    """

    possible_files = [

        os.path.join(
            PROJECT_ROOT,
            "outputs",
            "forecasts",
            "forecast_results.csv"
        ),

        os.path.join(
            PROJECT_ROOT,
            "outputs",
            "forecast_results.csv"
        ),

        os.path.join(
            PROJECT_ROOT,
            "outputs",
            "predictions.csv"
        )
    ]

    for file_path in possible_files:

        if os.path.exists(file_path):

            try:

                prediction_df = pd.read_csv(
                    file_path,
                    encoding="utf-8-sig",
                    low_memory=False
                )

                return prediction_df

            except Exception:

                try:

                    prediction_df = pd.read_csv(
                        file_path,
                        encoding="latin1",
                        low_memory=False
                    )

                    return prediction_df

                except Exception:
                    pass

    return None


# ============================================================
# FIND PREDICTION COLUMN
# ============================================================

def find_prediction_column(df):

    if df is None:
        return None

    possible_columns = [

        "predicted_revenue",
        "Predicted Revenue",
        "prediction",
        "Prediction",
        "predicted_sales",
        "Predicted Sales",
        "forecast",
        "Forecast",
        "forecast_revenue",
        "Forecast Revenue",
        "y_pred"
    ]

    return find_column(
        df,
        possible_columns
    )


# ============================================================
# FIND ENTITY COLUMN
# ============================================================

def find_entity_column(df, entity):

    if df is None:
        return None

    if entity == "sales_executive":

        possible = [
            "sales_executive",
            "Sales Executive",
            "User",
            "Executive"
        ]

    elif entity == "route":

        possible = [
            "route",
            "Route",
            "Route Name"
        ]

    elif entity == "outlet":

        possible = [
            "outlet",
            "Outlet",
            "Outlets Name",
            "Outlet Name"
        ]

    elif entity == "product":

        possible = [
            "product",
            "Product",
            "Product Name"
        ]

    else:

        return None

    return find_column(
        df,
        possible
    )


# ============================================================
# GET PREDICTED VALUE
# ============================================================

def get_predicted_value(
    prediction_df,
    entity,
    entity_value
):

    if prediction_df is None:
        return 0

    prediction_column = find_prediction_column(
        prediction_df
    )

    entity_column = find_entity_column(
        prediction_df,
        entity
    )

    if (
        prediction_column is None
        or entity_column is None
    ):
        return 0

    temp = prediction_df.copy()

    temp["_entity"] = (
        temp[entity_column]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    temp["_prediction"] = to_numeric_series(
        temp[prediction_column]
    )

    match = temp[
        temp["_entity"].str.lower()
        == str(entity_value).strip().lower()
    ]

    if match.empty:
        return 0

    return match["_prediction"].sum()


# ============================================================
# BUILD HIGHEST REVENUE ENTITY
# ============================================================

def build_entity_comparison(
    sales,
    prediction_df,
    entity
):

    actual = (
        sales
        .groupby(entity)["revenue"]
        .sum()
        .sort_values(
            ascending=False
        )
    )

    if actual.empty:
        return pd.DataFrame()

    top_entity = actual.index[0]

    actual_value = actual.iloc[0]

    predicted_value = get_predicted_value(
        prediction_df,
        entity,
        top_entity
    )

    result = pd.DataFrame({

        "Entity": [
            str(top_entity)
        ],

        "Actual Revenue": [
            actual_value
        ],

        "Predicted Revenue": [
            predicted_value
        ]
    })

    return result


# ============================================================
# BUILD LOWEST REVENUE ENTITY
# ============================================================

def build_lowest_entity_comparison(
    sales,
    prediction_df,
    entity
):
    """
    Identify the lowest revenue-generating entity.
    Used for sales executives and routes.
    """

    actual = (
        sales
        .groupby(entity)["revenue"]
        .sum()
        .sort_values(
            ascending=True
        )
    )

    if actual.empty:
        return pd.DataFrame()

    lowest_entity = actual.index[0]

    actual_value = actual.iloc[0]

    predicted_value = get_predicted_value(
        prediction_df,
        entity,
        lowest_entity
    )

    result = pd.DataFrame({

        "Entity": [
            str(lowest_entity)
        ],

        "Actual Revenue": [
            actual_value
        ],

        "Predicted Revenue": [
            predicted_value
        ]
    })

    return result


# ============================================================
# BUILD DECLINING OUTLET
# ============================================================

def build_declining_outlet(
    sales,
    prediction_df
):
    """
    Identify the outlet with the largest revenue decline.

    Compares the latest available month against
    the previous available month.
    """

    if "order_date" not in sales.columns:
        return pd.DataFrame()

    valid_sales = sales.dropna(
        subset=["order_date"]
    ).copy()

    if valid_sales.empty:
        return pd.DataFrame()

    valid_sales["period"] = (
        valid_sales["order_date"]
        .dt.to_period("M")
    )

    periods = sorted(
        valid_sales["period"].unique()
    )

    # --------------------------------------------------------
    # If only one period exists
    # --------------------------------------------------------

    if len(periods) < 2:

        outlet_revenue = (
            valid_sales
            .groupby("outlet")["revenue"]
            .sum()
            .sort_values()
        )

        if outlet_revenue.empty:
            return pd.DataFrame()

        outlet = outlet_revenue.index[0]

        actual = outlet_revenue.iloc[0]

        predicted = get_predicted_value(
            prediction_df,
            "outlet",
            outlet
        )

        return pd.DataFrame({

            "Entity": [
                str(outlet)
            ],

            "Previous Revenue": [
                0
            ],

            "Current Revenue": [
                actual
            ],

            "Revenue Change": [
                actual
            ],

            "Predicted Revenue": [
                predicted
            ]
        })

    # --------------------------------------------------------
    # Latest two periods
    # --------------------------------------------------------

    previous_period = periods[-2]

    current_period = periods[-1]

    previous = valid_sales[
        valid_sales["period"] == previous_period
    ]

    current = valid_sales[
        valid_sales["period"] == current_period
    ]

    previous_revenue = (
        previous
        .groupby("outlet")["revenue"]
        .sum()
    )

    current_revenue = (
        current
        .groupby("outlet")["revenue"]
        .sum()
    )

    comparison = pd.concat(
        [
            previous_revenue.rename(
                "Previous Revenue"
            ),

            current_revenue.rename(
                "Current Revenue"
            )
        ],
        axis=1
    ).fillna(0)

    comparison["Revenue Change"] = (
        comparison["Current Revenue"]
        - comparison["Previous Revenue"]
    )

    declining = comparison[
        comparison["Revenue Change"] < 0
    ].sort_values(
        "Revenue Change"
    )

    if declining.empty:
        return pd.DataFrame()

    outlet = declining.index[0]

    row = declining.iloc[0]

    predicted = get_predicted_value(
        prediction_df,
        "outlet",
        outlet
    )

    return pd.DataFrame({

        "Entity": [
            str(outlet)
        ],

        "Previous Revenue": [
            row["Previous Revenue"]
        ],

        "Current Revenue": [
            row["Current Revenue"]
        ],

        "Revenue Change": [
            row["Revenue Change"]
        ],

        "Predicted Revenue": [
            predicted
        ]
    })


# ============================================================
# TITLE
# ============================================================

st.title(
    "Smart FMCG Van Sales Intelligence"
)

st.caption(
    "AI-Powered FMCG Sales Decision Support Platform"
)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header(
    "Data Input"
)

uploaded_file = st.sidebar.file_uploader(
    "Upload FMCG Sales CSV",
    type=["csv"]
)


# ============================================================
# SESSION STATE
# ============================================================

if "sales_data" not in st.session_state:

    st.session_state.sales_data = None


if "raw_data" not in st.session_state:

    st.session_state.raw_data = None


# ============================================================
# LOAD CSV
# ============================================================

if uploaded_file is not None:

    try:

        with st.spinner(
            "Loading FMCG sales data..."
        ):

            # ------------------------------------------------
            # SAVE UPLOADED CSV TO DATA/RAW
            # ------------------------------------------------

            raw_folder = os.path.join(
                PROJECT_ROOT,
                "data",
                "raw"
            )

            os.makedirs(
                raw_folder,
                exist_ok=True
            )

            raw_file_path = os.path.join(
                raw_folder,
                "raw_sales.csv"
            )

            with open(
                raw_file_path,
                "wb"
            ) as file:

                file.write(
                    uploaded_file.getbuffer()
                )

            # ------------------------------------------------
            # READ CSV
            # ------------------------------------------------

            raw_df = read_sales_csv(
                uploaded_file
            )

            # ------------------------------------------------
            # PREPARE DASHBOARD DATA
            # ------------------------------------------------

            sales_df = prepare_sales_data(
                raw_df
            )

            # ------------------------------------------------
            # STORE IN SESSION
            # ------------------------------------------------

            st.session_state.raw_data = raw_df

            st.session_state.sales_data = sales_df

            st.sidebar.success(
                "CSV loaded and saved successfully."
            )

            st.sidebar.caption(
                "Saved to data/raw/raw_sales.csv"
            )

    except Exception as error:

        st.error(
            "The CSV could not be processed."
        )

        st.exception(error)

        st.stop()

# ============================================================
# CHECK DATA
# ============================================================

if st.session_state.sales_data is None:

    st.info(
        "Upload the FMCG sales CSV from the sidebar to begin."
    )

    st.markdown(
        """
        ## Smart FMCG Van Sales Intelligence

        This platform converts FMCG sales data into three
        management decision-support dashboards.

        **Dashboard 1 — Actual Sales Performance**

        Shows what actually happened in the business.

        **Dashboard 2 — ML Sales Battle Engine**

        Uses machine learning to identify revenue at risk,
        growth opportunities, anomalies, forecasts and
        recommended actions.

        **Dashboard 3 — Performance Intelligence**

        Allows management to investigate a specific route,
        outlet or sales executive and compare actual
        performance with predicted performance.
        """
    )

    st.stop()


# ============================================================
# RETRIEVE DATA
# ============================================================

sales = st.session_state.sales_data.copy()


# ============================================================
# BASIC CHECK
# ============================================================

if sales.empty:

    st.warning(
        "The uploaded CSV contains no usable sales records."
    )

    st.stop()


# ============================================================
# LOAD PREDICTIONS
# ============================================================

prediction_df = load_prediction_output()


# ============================================================
# TOTAL ACTUAL REVENUE
# ============================================================

total_revenue = sales[
    "revenue"
].sum()


# ============================================================
# TOTAL PREDICTED REVENUE
# ============================================================

total_predicted_revenue = 0

if prediction_df is not None:

    prediction_column = find_prediction_column(
        prediction_df
    )

    if prediction_column is not None:

        total_predicted_revenue = to_numeric_series(
            prediction_df[prediction_column]
        ).sum()


# ============================================================
# HIGHEST REVENUE-GENERATING EXECUTIVE
# ============================================================

executive_comparison = build_entity_comparison(
    sales,
    prediction_df,
    "sales_executive"
)


# ============================================================
# LOWEST REVENUE-GENERATING EXECUTIVE
# ============================================================

lowest_executive_comparison = (
    build_lowest_entity_comparison(
        sales,
        prediction_df,
        "sales_executive"
    )
)


# ============================================================
# HIGHEST REVENUE-GENERATING ROUTE
# ============================================================

route_comparison = build_entity_comparison(
    sales,
    prediction_df,
    "route"
)


# ============================================================
# LOWEST REVENUE-GENERATING ROUTE
# ============================================================

lowest_route_comparison = (
    build_lowest_entity_comparison(
        sales,
        prediction_df,
        "route"
    )
)


# ============================================================
# HIGHEST REVENUE-GENERATING OUTLET
# ============================================================

outlet_comparison = build_entity_comparison(
    sales,
    prediction_df,
    "outlet"
)


# ============================================================
# HIGHEST REVENUE-GENERATING PRODUCT
# ============================================================

product_comparison = build_entity_comparison(
    sales,
    prediction_df,
    "product"
)


# ============================================================
# TOP DECLINING OUTLET
# ============================================================

declining_outlet = build_declining_outlet(
    sales,
    prediction_df
)


# ============================================================
# EXECUTIVE SUMMARY
# ============================================================

st.header(
    "Sales Intelligence Overview"
)

st.write(
    "Management view of actual revenue and available "
    "machine-learning revenue predictions."
)


# ============================================================
# REVENUE KPIs
# ============================================================

k1, k2 = st.columns(2)


with k1:

    st.metric(
        "Total Actual Revenue",
        f"UGX {total_revenue:,.0f}"
    )


with k2:

    if total_predicted_revenue > 0:

        st.metric(
            "Total Predicted Revenue",
            f"UGX {total_predicted_revenue:,.0f}"
        )

    else:

        st.metric(
            "Total Predicted Revenue",
            "Not available"
        )


# ============================================================
# HIGHEST REVENUE-GENERATING EXECUTIVE
# ============================================================

st.subheader(
    "Highest Revenue-Generating Sales Executive"
)

if not executive_comparison.empty:

    executive_display = executive_comparison.copy()

    executive_display = executive_display.melt(
        id_vars=["Entity"],
        value_vars=[
            "Actual Revenue",
            "Predicted Revenue"
        ],
        var_name="Revenue Type",
        value_name="Revenue"
    )

    st.bar_chart(
        executive_display,
        x="Entity",
        y="Revenue",
        color="Revenue Type",
        use_container_width=True
    )

    top_executive = executive_comparison.iloc[0]

    st.write(
        f"Top executive: **{top_executive['Entity']}** | "
        f"Actual revenue: **UGX {top_executive['Actual Revenue']:,.0f}** | "
        f"Predicted revenue: **UGX {top_executive['Predicted Revenue']:,.0f}**"
    )


# ============================================================
# LOWEST REVENUE-GENERATING EXECUTIVE
# ============================================================

st.subheader(
    "Lowest Revenue-Generating Sales Executive"
)

if not lowest_executive_comparison.empty:

    lowest_executive_display = (
        lowest_executive_comparison.copy()
    )

    lowest_executive_display = (
        lowest_executive_display.melt(
            id_vars=["Entity"],
            value_vars=[
                "Actual Revenue",
                "Predicted Revenue"
            ],
            var_name="Revenue Type",
            value_name="Revenue"
        )
    )

    st.bar_chart(
        lowest_executive_display,
        x="Entity",
        y="Revenue",
        color="Revenue Type",
        use_container_width=True
    )

    lowest_executive = (
        lowest_executive_comparison.iloc[0]
    )

    st.write(
        f"Lowest executive: **{lowest_executive['Entity']}** | "
        f"Actual revenue: **UGX {lowest_executive['Actual Revenue']:,.0f}** | "
        f"Predicted revenue: **UGX {lowest_executive['Predicted Revenue']:,.0f}**"
    )


# ============================================================
# HIGHEST REVENUE-GENERATING ROUTE
# ============================================================

st.subheader(
    "Highest Revenue-Generating Route"
)

if not route_comparison.empty:

    route_display = route_comparison.copy()

    route_display = route_display.melt(
        id_vars=["Entity"],
        value_vars=[
            "Actual Revenue",
            "Predicted Revenue"
        ],
        var_name="Revenue Type",
        value_name="Revenue"
    )

    st.bar_chart(
        route_display,
        x="Entity",
        y="Revenue",
        color="Revenue Type",
        use_container_width=True
    )

    top_route = route_comparison.iloc[0]

    st.write(
        f"Top route: **{top_route['Entity']}** | "
        f"Actual revenue: **UGX {top_route['Actual Revenue']:,.0f}** | "
        f"Predicted revenue: **UGX {top_route['Predicted Revenue']:,.0f}**"
    )


# ============================================================
# LOWEST REVENUE-GENERATING ROUTE
# ============================================================

st.subheader(
    "Lowest Revenue-Generating Route"
)

if not lowest_route_comparison.empty:

    lowest_route_display = (
        lowest_route_comparison.copy()
    )

    lowest_route_display = (
        lowest_route_display.melt(
            id_vars=["Entity"],
            value_vars=[
                "Actual Revenue",
                "Predicted Revenue"
            ],
            var_name="Revenue Type",
            value_name="Revenue"
        )
    )

    st.bar_chart(
        lowest_route_display,
        x="Entity",
        y="Revenue",
        color="Revenue Type",
        use_container_width=True
    )

    lowest_route = (
        lowest_route_comparison.iloc[0]
    )

    st.write(
        f"Lowest route: **{lowest_route['Entity']}** | "
        f"Actual revenue: **UGX {lowest_route['Actual Revenue']:,.0f}** | "
        f"Predicted revenue: **UGX {lowest_route['Predicted Revenue']:,.0f}**"
    )


# ============================================================
# HIGHEST REVENUE-GENERATING OUTLET
# ============================================================

st.subheader(
    "Highest Revenue-Generating Outlet"
)

if not outlet_comparison.empty:

    outlet_display = outlet_comparison.copy()

    outlet_display = outlet_display.melt(
        id_vars=["Entity"],
        value_vars=[
            "Actual Revenue",
            "Predicted Revenue"
        ],
        var_name="Revenue Type",
        value_name="Revenue"
    )

    st.bar_chart(
        outlet_display,
        x="Entity",
        y="Revenue",
        color="Revenue Type",
        use_container_width=True
    )

    top_outlet = outlet_comparison.iloc[0]

    st.write(
        f"Top outlet: **{top_outlet['Entity']}** | "
        f"Actual revenue: **UGX {top_outlet['Actual Revenue']:,.0f}** | "
        f"Predicted revenue: **UGX {top_outlet['Predicted Revenue']:,.0f}**"
    )


# ============================================================
# HIGHEST REVENUE-GENERATING PRODUCT
# ============================================================

st.subheader(
    "Highest Revenue-Generating Product"
)

if not product_comparison.empty:

    product_display = product_comparison.copy()

    product_display = product_display.melt(
        id_vars=["Entity"],
        value_vars=[
            "Actual Revenue",
            "Predicted Revenue"
        ],
        var_name="Revenue Type",
        value_name="Revenue"
    )

    st.bar_chart(
        product_display,
        x="Entity",
        y="Revenue",
        color="Revenue Type",
        use_container_width=True
    )

    top_product = product_comparison.iloc[0]

    st.write(
        f"Top product: **{top_product['Entity']}** | "
        f"Actual revenue: **UGX {top_product['Actual Revenue']:,.0f}** | "
        f"Predicted revenue: **UGX {top_product['Predicted Revenue']:,.0f}**"
    )


# ============================================================
# TOP DECLINING OUTLET
# ============================================================

st.subheader(
    "Top Declining Outlet by Revenue"
)

if not declining_outlet.empty:

    declining_display = declining_outlet.copy()

    declining_display = declining_display.melt(
        id_vars=["Entity"],
        value_vars=[
            "Previous Revenue",
            "Current Revenue"
        ],
        var_name="Revenue Period",
        value_name="Revenue"
    )

    st.bar_chart(
        declining_display,
        x="Entity",
        y="Revenue",
        color="Revenue Period",
        use_container_width=True
    )

    declining = declining_outlet.iloc[0]

    st.write(
        f"Top declining outlet: **{declining['Entity']}** | "
        f"Previous revenue: **UGX {declining['Previous Revenue']:,.0f}** | "
        f"Current revenue: **UGX {declining['Current Revenue']:,.0f}** | "
        f"Revenue change: **UGX {declining['Revenue Change']:,.0f}** | "
        f"Predicted revenue: **UGX {declining['Predicted Revenue']:,.0f}**"
    )

else:

    st.info(
        "No declining outlet could be identified "
        "from the available periods."
    )


# ============================================================
# MANAGEMENT DASHBOARDS
# ============================================================

st.header(
    "Management Dashboards"
)


# ============================================================
# DASHBOARD 1
# ============================================================

st.subheader(
    "Dashboard 1 — Actual Sales Performance"
)

st.write(
    """
    **Question: What happened?**

    This dashboard provides the descriptive sales report.

    It analyses actual revenue, transaction volume, units sold,
    average order value, sales growth, sales versus target,
    daily, weekly and monthly trends, routes, outlets, products
    and sales executives.

    It also provides detailed performance tables for management
    reporting.
    """
)

try:

    st.page_link(
        "pages/1_Actual_Sales_Dashboard.py",
        label="Open Actual Sales Performance"
    )

except Exception:

    pass


# ============================================================
# DASHBOARD 2
# ============================================================

st.subheader(
    "Dashboard 2 — ML Sales Battle Engine"
)

st.write(
    """
    **Question: What should management do?**

    This is the predictive and prescriptive intelligence centre.

    It identifies revenue at risk, growth opportunities,
    declining outlets, declining routes, declining products,
    sales anomalies, future sales forecasts and recommended
    management actions.

    The dashboard is intended to turn machine-learning results
    into practical sales decisions.
    """
)

try:

    st.page_link(
        "pages/2_ML_Sales_Battle_Engine.py",
        label="Open ML Sales Battle Engine"
    )

except Exception:

    pass


# ============================================================
# DASHBOARD 3
# ============================================================

st.subheader(
    "Dashboard 3 — Performance Intelligence"
)

st.write(
    """
    **Question: What happened to this entity, what will happen
    next, and what should we do?**

    Management can select a route, outlet or sales executive.

    The dashboard provides actual revenue, transactions, units,
    average order value, actual growth, predicted revenue,
    predicted growth, predicted transactions, forecast confidence,
    actual-versus-predicted performance, risks, opportunities,
    key ML drivers and recommended actions.
    """
)

try:

    st.page_link(
        "pages/3_Performance_Intelligence.py",
        label="Open Performance Intelligence"
    )

except Exception:

    pass


# ============================================================
# FULL REPORTING
# ============================================================

st.header(
    "Full Reports"
)

st.write(
    """
    The three dashboards provide progressively deeper levels
    of analysis.

    **Actual Sales Performance**
    — historical and descriptive reporting.

    **ML Sales Battle Engine**
    — forecasting, classification, anomaly detection,
    segmentation, recommendations and management actions.

    **Performance Intelligence**
    — entity-level investigation and actual-versus-predicted
    performance.

    Together, these form the complete AI-driven FMCG Sales
    Decision Support Platform.
    """
)


# ============================================================
# DATA STATUS
# ============================================================

st.subheader(
    "Data Status"
)

c1, c2, c3 = st.columns(3)


with c1:

    st.metric(
        "Sales Records",
        f"{len(sales):,}"
    )


with c2:

    st.metric(
        "Products",
        f"{sales['product'].nunique():,}"
    )


with c3:

    st.metric(
        "Outlets",
        f"{sales['outlet'].nunique():,}"
    )