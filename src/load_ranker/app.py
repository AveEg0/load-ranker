from pathlib import Path

import streamlit as st

from load_ranker.ranker import filter_by_origin, load_and_clean, rank

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "loads.csv"

st.title("Load Ranker")
st.caption("Rank freight loads by true $/mile (deadhead included)")


@st.cache_data
def get_data(path):
    df, _ = load_and_clean(path)
    return df


@st.cache_data
def convert_to_download(df):
    return df.to_csv(index=False).encode("utf-8")


df = get_data(DATA_PATH)

col1, col2 = st.columns(2)
with col1:
    equipment = st.selectbox("Equipment", ["all"] + sorted(df["equipment"].unique()))
with col2:
    min_rpm = st.slider("Min true $/mile", 0.0, 4.0, 2.0, step=0.1)

top_n = st.number_input("Show top N", 1, 50, 10)
origin = st.text_input("Origin")

eq = None if equipment == "all" else equipment
result = rank(filter_by_origin(df, origin), equipment=eq, min_rpm=min_rpm, top=top_n)

st.metric("Loads matching", len(result))
st.dataframe(result, width="stretch")

st.subheader("Market summary by equipment")
st.dataframe(
    df.groupby("equipment")
    .agg(count=("load_id", "count"), avg_true_rpm=("true_rpm", "mean"))
    .round(2)
)

st.subheader("Chart per equipment")
st.bar_chart(df["equipment"].value_counts())

csv = convert_to_download(result)
st.download_button(
    label="Download CSV",
    data=csv,
    file_name=f"top_{top_n}_{eq or 'all'}.csv",
    mime="text/csv",
)
