import os
import pandas as pd
import streamlit as st
import plotly.express as px


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="ML Sales Battle Engine",
    page_icon="",
    layout="wide"
)


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)


# ============================================================
# DATA PATHS
# ============================================================

OUTPUT_DIR = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "ml_actions"
)

FORECAST_FILE = os.path.join(
    PROJECT_ROOT,
    "outputs",
    "forecasts",
    "forecast_results.csv"
)

CLEAN_SALES_FILE = os.path.join(
    PROJECT_ROOT,
    "data",
    "processed",
    "clean_sales.csv"
)


# ============================================================
# LOAD CSV
# ============================================================

@st.cache_data
def load_csv(path):

    if not os.path.exists(path):
        return pd.DataFrame()

    try:

        return pd.read_csv(
            path,
            low_memory=False
        )

    except Exception as e:

        st.error(
            f"Unable to load file:\n{path}\n\n{e}"
        )

        return pd.DataFrame()


# ============================================================
# LOAD DATA
# ============================================================

forecast = load_csv(
    FORECAST_FILE
)

outlet_actions = load_csv(
    os.path.join(
        OUTPUT_DIR,
        "outlet_actions.csv"
    )
)

route_actions = load_csv(
    os.path.join(
        OUTPUT_DIR,
        "route_actions.csv"
    )
)

executive_actions = load_csv(
    os.path.join(
        OUTPUT_DIR,
        "executive_actions.csv"
    )
)

management_plan = load_csv(
    os.path.join(
        OUTPUT_DIR,
        "management_action_plan.csv"
    )
)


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

        key = str(candidate).strip().lower()

        if key in normalized:
            return normalized[key]

    return None


def format_ugx(value):

    try:
        return f"UGX {float(value):,.0f}"

    except:
        return "UGX 0"


def prepare_revenue_columns(df):

    df = df.copy()

    actual_column = find_column(
        df,
        [
            "Actual_Revenue",
            "Actual Revenue",
            "actual_revenue",
            "actual revenue"
        ]
    )

    predicted_column = find_column(
        df,
        [
            "Predicted Revenue",
            "Predicted_Revenue",
            "predicted_revenue",
            "predicted revenue"
        ]
    )

    if actual_column:

        df["Actual"] = pd.to_numeric(
            df[actual_column],
            errors="coerce"
        ).fillna(0)

    if predicted_column:

        df["Predicted"] = pd.to_numeric(
            df[predicted_column],
            errors="coerce"
        ).fillna(0)

    if (
        "Actual" in df.columns
        and "Predicted" in df.columns
    ):

        df["Variance"] = (
            df["Predicted"]
            - df["Actual"]
        )

        df["Variance %"] = (
            df["Variance"]
            .div(
                df["Actual"].replace(0, pd.NA)
            )
            .mul(100)
            .fillna(0)
            .round(2)
        )

    return df


# ============================================================
# HEADER
# ============================================================

st.title(
    "ML Sales Battle Engine"
)

st.caption(
    "AI-driven sales intelligence, forecasting and recommended actions"
)


# ============================================================
# FORECAST KPI SECTION
# ============================================================

st.subheader(
    "AI Sales Forecast"
)

if not forecast.empty:

    forecast_row = forecast.iloc[0]

    model_column = find_column(
        forecast,
        [
            "Model",
            "Recommended Model",
            "model"
        ]
    )

    prediction_column = find_column(
        forecast,
        [
            "Predicted Revenue",
            "Predicted_Revenue",
            "prediction"
        ]
    )

    date_column = find_column(
        forecast,
        [
            "Forecast Date",
            "forecast_date",
            "Date"
        ]
    )

    model = (
        forecast_row[model_column]
        if model_column
        else "XGBoost"
    )

    predicted_revenue = (
        pd.to_numeric(
            forecast_row[prediction_column],
            errors="coerce"
        )
        if prediction_column
        else 0
    )

    forecast_date = (
        forecast_row[date_column]
        if date_column
        else ""
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Predicted Revenue",
            format_ugx(predicted_revenue)
        )

    with col2:

        st.metric(
            "Winning Model",
            str(model)
        )

    with col3:

        st.metric(
            "Forecast Date",
            str(forecast_date)
        )

else:

    st.warning(
        "Forecast results are not available."
    )


# ============================================================
# FORECAST INTELLIGENCE
# ============================================================

st.divider()

st.subheader(
    "Forecast Intelligence"
)

if not management_plan.empty:

    management_metric_column = find_column(
        management_plan,
        [
            "Metric",
            "metric"
        ]
    )

    management_value_column = find_column(
        management_plan,
        [
            "Value",
            "value"
        ]
    )

    if (
        management_metric_column
        and management_value_column
    ):

        latest_actual = pd.to_numeric(
            management_plan.loc[
                management_plan[
                    management_metric_column
                ]
                == "Latest Actual Revenue",
                management_value_column
            ],
            errors="coerce"
        )

        xgb_forecast = pd.to_numeric(
            management_plan.loc[
                management_plan[
                    management_metric_column
                ]
                == "XGBoost Predicted Revenue",
                management_value_column
            ],
            errors="coerce"
        )

        if (
            not latest_actual.empty
            and not xgb_forecast.empty
        ):

            comparison = pd.DataFrame(
                {
                    "Metric": [
                        "Latest Actual",
                        "XGBoost Forecast"
                    ],

                    "Revenue": [
                        latest_actual.iloc[0],
                        xgb_forecast.iloc[0]
                    ]
                }
            )

            fig = px.bar(
                comparison,
                x="Metric",
                y="Revenue",
                text="Revenue",
                title="Latest Actual vs XGBoost Forecast"
            )

            fig.update_traces(
                texttemplate="UGX %{text:,.0f}",
                textposition="outside"
            )

            fig.update_layout(
                yaxis_title="Revenue (UGX)",
                xaxis_title="",
                height=420
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# ============================================================
# PRIORITY OUTLET INTELLIGENCE
# ============================================================

st.divider()

st.subheader(
    "Priority Outlet Intelligence"
)

if not outlet_actions.empty:

    outlet_data = prepare_revenue_columns(
        outlet_actions
    )

    outlet_name_column = find_column(
        outlet_data,
        [
            "Outlet Name",
            "outlet_name",
            "outlet",
            "Outlets",
            "Outlet",
            "Outlet_Name"
        ]
    )

    outlet_id_column = find_column(
        outlet_data,
        [
            "Outlet ID",
            "outlet_id",
            "Outlet_Id",
            "outlet id"
        ]
    )

    if outlet_name_column:

        outlet_data["Outlet Display"] = (
            outlet_data[
                outlet_name_column
            ].astype(str)
        )

    elif outlet_id_column:

        outlet_data["Outlet Display"] = (
            "Outlet "
            + outlet_data[
                outlet_id_column
            ].astype(str)
        )

    else:

        outlet_data["Outlet Display"] = (
            "Outlet "
            + outlet_data.index.astype(str)
        )

    outlet_chart = (
        outlet_data
        .sort_values(
            "Actual",
            ascending=False
        )
        .head(10)
        .copy()
    )

    if (
        "Actual" in outlet_chart.columns
        and "Predicted" in outlet_chart.columns
    ):

        chart_data = outlet_chart.melt(
            id_vars=[
                "Outlet Display"
            ],

            value_vars=[
                "Actual",
                "Predicted"
            ],

            var_name="Revenue Type",
            value_name="Revenue"
        )

        fig = px.bar(
            chart_data,
            x="Outlet Display",
            y="Revenue",
            color="Revenue Type",
            barmode="group",
            title="Top 10 Priority Outlets — Actual vs Predicted"
        )

        fig.update_layout(
            xaxis_title="Outlet",
            yaxis_title="Revenue (UGX)",
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------------------------------
    # Outlet table
    # --------------------------------------------------------

    display_columns = []

    for column in [
        outlet_name_column,
        outlet_id_column,
        "Actual",
        "Predicted",
        "Variance",
        "Variance %",
        "Priority",
        "Action"
    ]:

        if (
            column
            and column in outlet_data.columns
        ):

            display_columns.append(column)

    if display_columns:

        display_table = (
            outlet_data[
                display_columns
            ]
            .head(20)
            .copy()
        )

        rename_map = {}

        if outlet_name_column:

            rename_map[
                outlet_name_column
            ] = "Outlet Name"

        if outlet_id_column:

            rename_map[
                outlet_id_column
            ] = "Outlet ID"

        rename_map.update(
            {
                "Actual": "Actual Revenue",
                "Predicted": "Predicted Revenue",
                "Variance": "Variance",
                "Variance %": "Variance %"
            }
        )

        display_table = display_table.rename(
            columns=rename_map
        )

        st.dataframe(
            display_table,
            use_container_width=True,
            hide_index=True
        )

else:

    st.info(
        "Outlet actions are not available."
    )


# ============================================================
# PRIORITY ROUTE INTELLIGENCE
# ============================================================

st.divider()

st.subheader(
    "Priority Route Intelligence"
)

if not route_actions.empty:

    route_data = prepare_revenue_columns(
        route_actions
    )

    route_column = find_column(
        route_data,
        [
            "route",
            "Route",
            "route_name",
            "Route Name"
        ]
    )

    if route_column:

        route_data["Route Display"] = (
            route_data[
                route_column
            ].astype(str)
        )

    else:

        route_data["Route Display"] = (
            "Route "
            + route_data.index.astype(str)
        )

    route_chart = (
        route_data
        .sort_values(
            "Actual",
            ascending=False
        )
        .head(10)
        .copy()
    )

    if (
        "Actual" in route_chart.columns
        and "Predicted" in route_chart.columns
    ):

        chart_data = route_chart.melt(
            id_vars=[
                "Route Display"
            ],

            value_vars=[
                "Actual",
                "Predicted"
            ],

            var_name="Revenue Type",
            value_name="Revenue"
        )

        fig = px.bar(
            chart_data,
            x="Route Display",
            y="Revenue",
            color="Revenue Type",
            barmode="group",
            title="Top 10 Priority Routes — Actual vs Predicted"
        )

        fig.update_layout(
            xaxis_title="Route",
            yaxis_title="Revenue (UGX)",
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------------------------------
    # Route table
    # --------------------------------------------------------

    display_columns = []

    for column in [
        route_column,
        "Actual",
        "Predicted",
        "Variance",
        "Variance %",
        "Priority",
        "Action"
    ]:

        if (
            column
            and column in route_data.columns
        ):

            display_columns.append(column)

    if display_columns:

        display_table = (
            route_data[
                display_columns
            ]
            .head(20)
            .copy()
        )

        rename_map = {}

        if route_column:

            rename_map[
                route_column
            ] = "Route"

        rename_map.update(
            {
                "Actual": "Actual Revenue",
                "Predicted": "Predicted Revenue"
            }
        )

        display_table = display_table.rename(
            columns=rename_map
        )

        st.dataframe(
            display_table,
            use_container_width=True,
            hide_index=True
        )

else:

    st.info(
        "Route actions are not available."
    )


# ============================================================
# SALES EXECUTIVE INTELLIGENCE
# ============================================================

st.divider()

st.subheader(
    "Priority Sales Executive Intelligence"
)

if not executive_actions.empty:

    executive_data = prepare_revenue_columns(
        executive_actions
    )

    executive_column = find_column(
        executive_data,
        [
            "sales_executive",
            "Sales Executive",
            "sales executive",
            "executive",
            "Executive"
        ]
    )

    if executive_column:

        executive_data["Executive Display"] = (
            executive_data[
                executive_column
            ]
            .astype(str)
            .str[:35]
        )

    else:

        executive_data["Executive Display"] = (
            "Executive "
            + executive_data.index.astype(str)
        )

    executive_chart = (
        executive_data
        .sort_values(
            "Actual",
            ascending=False
        )
        .head(10)
        .copy()
    )

    if (
        "Actual" in executive_chart.columns
        and "Predicted" in executive_chart.columns
    ):

        chart_data = executive_chart.melt(
            id_vars=[
                "Executive Display"
            ],

            value_vars=[
                "Actual",
                "Predicted"
            ],

            var_name="Revenue Type",
            value_name="Revenue"
        )

        fig = px.bar(
            chart_data,
            x="Executive Display",
            y="Revenue",
            color="Revenue Type",
            barmode="group",
            title="Top 10 Sales Executives — Actual vs Predicted"
        )

        fig.update_layout(
            xaxis_title="Sales Executive",
            yaxis_title="Revenue (UGX)",
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------------------------------
    # Executive table
    # --------------------------------------------------------

    display_columns = []

    for column in [
        executive_column,
        "Actual",
        "Predicted",
        "Variance",
        "Variance %",
        "Priority",
        "Action"
    ]:

        if (
            column
            and column in executive_data.columns
        ):

            display_columns.append(column)

    if display_columns:

        display_table = (
            executive_data[
                display_columns
            ]
            .head(20)
            .copy()
        )

        rename_map = {}

        if executive_column:

            rename_map[
                executive_column
            ] = "Sales Executive"

        rename_map.update(
            {
                "Actual": "Actual Revenue",
                "Predicted": "Predicted Revenue"
            }
        )

        display_table = display_table.rename(
            columns=rename_map
        )

        st.dataframe(
            display_table,
            use_container_width=True,
            hide_index=True
        )

else:

    st.info(
        "Sales executive actions are not available."
    )


# ============================================================
# MANAGEMENT ACTION PLAN
# ============================================================

st.divider()

st.subheader(
    "Management Action Plan"
)

if not management_plan.empty:

    st.dataframe(
        management_plan,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "Management action plan is not available."
    )


# ============================================================
# REFRESH
# ============================================================

st.divider()

if st.button(
    "Refresh ML Intelligence"
):

    st.cache_data.clear()

    st.rerun()