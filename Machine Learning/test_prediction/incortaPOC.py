import streamlit as st
import pandas as pd
import asyncio
import re
import requests
import time
from http.client import HTTPException
from together.error import RateLimitError
from config import client, API_URL, TOKEN

st.title("Sentiment Analysis Table App")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame()

if "refresh_counter" not in st.session_state:
    st.session_state.refresh_counter = 0
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()

def fetch_data(start_row: int = 0, page_size: int = 20) -> pd.DataFrame:
    payload = {
        "pagination": {
            "startRow": str(start_row),
            "pageSize": str(page_size)
        }
    }
    response = requests.post(API_URL, headers=HEADERS, json=payload, timeout=10)
    response.raise_for_status()
    json_data = response.json()

    headers = json_data.get("headers", {})
    data = json_data.get("data", [])

    if not data:
        return pd.DataFrame()

    col_names = [headers.get(str(i), f"col_{i}") for i in range(len(data[0]))]
    df_new = pd.DataFrame(data, columns=col_names)

    if "LLM_Response" in st.session_state.df.columns:
        df_new["LLM_Response"] = st.session_state.df.get("LLM_Response", [""] * len(df_new))

    return df_new

table_placeholder = st.empty()

def render_table() -> pd.DataFrame:
    df_latest = fetch_data()
    with table_placeholder.container():
        if not df_latest.empty:
            st.write("Live API Data (editable):")
            edited = st.data_editor(
                df_latest,
                num_rows="dynamic",
                use_container_width=True,
                key=f"api_table_{time.time()}"
            )
            st.subheader("📊 Quick Insights")
            st.write("Row Count:", len(edited))
            st.write("Columns:", list(edited.columns))
            st.session_state.df = edited
            return edited
        else:
            st.warning("No data received from API yet.")
            st.session_state.df = df_latest
            return df_latest

with st.sidebar:
    auto_refresh = st.checkbox("Auto refresh", value=False)
    refresh_seconds = st.number_input("Refresh interval (s)", min_value=2, max_value=300, value=10, step=1)

    if st.button("Refresh table now", key="manual_refresh"):
        st.session_state.refresh_counter += 1
        st.session_state.last_refresh = time.time()
        table_placeholder.empty()
        render_table()

if auto_refresh:
    if time.time() - st.session_state.last_refresh > refresh_seconds:
        st.session_state.refresh_counter += 1
        st.session_state.last_refresh = time.time()
        table_placeholder.empty()
        render_table()

edited_df = render_table()
st.session_state.df = edited_df

insights_placeholder = st.empty()

async def fetch_recommendation(messages, max_retries: int = 5):
    delay = 1
    for attempt in range(max_retries):
        try:
            return client.chat.completions.create(
                model="meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8",
                messages=messages,
                stream=True
            )
        except RateLimitError:
            if attempt < max_retries - 1:
                await asyncio.sleep(delay)
                delay *= 2
            else:
                raise

async def analyze_sentiment():
    with open("prompts/sentiment_analysis.txt", "r") as f:
        system_prompt = f.read()

    df = st.session_state.df.copy()
    n = len(df)
    progress_bar = st.progress(0)

    first_col = df.columns[0]

    if "LLM_Response" not in df.columns:
        df["LLM_Response"] = [""] * len(df)

    for i, txt in enumerate(df[first_col]):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": str(txt)}
        ]
        try:
            response_stream = await fetch_recommendation(messages)
        except RateLimitError:
            raise HTTPException(status_code=429, detail="Rate limit exceeded, please try again later.")

        result = []
        for token in response_stream:
            if hasattr(token, "choices") and token.choices:
                delta = token.choices[0].delta.content
                if delta:
                    result.append(delta)

        sentiment = re.findall(r'<sentiment>(.*?)</sentiment>', "".join(result).strip(), re.DOTALL)
        df.at[i, "LLM_Response"] = sentiment

        progress_bar.progress((i + 1) / n)

    st.session_state.df = df
    st.success("Analysis complete")

    with insights_placeholder.container():
        st.subheader("📊 Insights")
        response_counts = df["LLM_Response"].value_counts()
        st.bar_chart(response_counts)
        st.write("### Example Responses")
        st.dataframe(df[[first_col, "LLM_Response"]].head(5))

if st.button("Analyze Sentiment"):
    asyncio.run(analyze_sentiment())
