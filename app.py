import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title= "Executive BI Dashboard",
    layout= "wide"
)

st.title("Executive BI Dashboard")
st.write("Welcome to our Sales Analysis Dashboard")

#Load Dataset
df= pd.read_csv("data/Sample - Superstore.csv", encoding="cp1252")

st.subheader("Raw Dataset")
st.dataframe(df.head())

st.write("Dataset Shape:", df.shape)

st.write("Dataset information")
st.write(df.dtypes)

#Data inspection
st.subheader("Data Information")
st.write("Missing Values")
st.write(df.isnull().sum())

st.write("Duplicate Rows")
st.write(df.duplicated().sum())

st.write("Statistical Summary")
st.write(df.describe())

#Data Cleaning
df = df.drop_duplicates()
df = df.dropna(subset=[
    "Order Date",
    "Sales",
    "Profit",
    "Category"
])
df["Order Date"] =pd.to_datetime(df["Order Date"])

st.subheader("Cleaned Dataset")
st.dataframe(df.head())

st.write("Rows After Cleaning:",df.shape[0])
st.write("Remaining Missing Values")
st.write(df.isnull().sum())

#Sidebar Filters
st.sidebar.title("Dashboard Filters")
selected_region = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=df["Region"].unique()
)
selected_category = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=df["Category"].unique()
)
selected_segment = st.sidebar.multiselect(
    "Select Segment",
    df["Segment"].unique(),
    default=df["Segment"].unique()
)
#Apply Filters
filtered_df = df[
    (df["Region"].isin(selected_region)) &
    (df["Category"].isin(selected_category)) &
    (df["Segment"].isin(selected_segment))
]
# Filtered KPI Calculations

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
average_sales = filtered_df["Sales"].mean()

st.subheader("Business Performance")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Total Profit", f"${total_profit:,.2f}")
col3.metric("Total Orders", f"{total_orders:,}")
col4.metric("Average Sales", f"${average_sales:,.2f}")

#Sales Trend
st.subheader("Sales Trend")

monthly_sales = (
    filtered_df.groupby(
        pd.Grouper(key="Order Date", freq="MS")
    )["Sales"].sum().reset_index()
)
fig1 = px.line(
    monthly_sales,
    x="Order Date",
    y="Sales",
    title="Monthly Sales Trend",
    markers=True
)

st.plotly_chart(fig1, use_container_width=True)

#Category Comparsion
st.subheader("Category Sales Comparison")

category_sales = (
    filtered_df.groupby("Category")["Sales"]
    .sum().reset_index()
)
fig2 = px.bar(
    category_sales,
    x="Category",
    y="Sales",
    color="Category",
    title="Sales by Category"
)

st.plotly_chart(fig2, use_container_width=True)

#Sales and Profit Relationship
st.subheader("Sales vs Profit Analysis")

fig3 = px.scatter(
    filtered_df,
    x="Sales",
    y="Profit",
    color="Category",
    hover_data=["Product Name"],
    title="Relationship Between Sales and Profit"
)

st.plotly_chart(fig3, use_container_width=True)

#Automated Insights
st.subheader("Automated Business Insights")

if not filtered_df.empty:

    best_region = (
        filtered_df.groupby("Region")["Sales"]
        .sum().idxmax()
    )

    best_category = (
        filtered_df.groupby("Category")["Sales"]
        .sum().idxmax()
    )

    total_profit = filtered_df["Profit"].sum()

    st.success(
        f"The best performing region is {best_region}."
    )

    st.info(
        f"The highest selling category is {best_category}."
    )

    if total_profit > 0:
        st.success("The business is generating positive profit.")
    elif total_profit < 0:
        st.warning("The business is experiencing a loss.")
    else:
        st.info("The business has zero profit.")

else:
    st.warning("No data available for the selected filters.")

# Download Filtered Data
st.subheader("Download Your Data")

csv = filtered_df.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)