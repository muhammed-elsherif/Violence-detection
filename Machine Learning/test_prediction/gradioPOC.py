import gradio as gr
import pandas as pd
import requests
import re
import asyncio
import time
from http.client import HTTPException
from together.error import RateLimitError
from config import client, API_URL, TOKEN

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

state_df = pd.DataFrame()
last_refresh = time.time()

def fetch_data(start_row: int = 0, page_size: int = 20, existing_df=None):
    payload = {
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

    # keep LLM_Response column if it exists
    if existing_df is not None and "LLM_Response" in existing_df.columns:
        df_new["LLM_Response"] = existing_df.get("LLM_Response", [""] * len(df_new))
    return df_new


# --- Recommendation fetch ---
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

# --- Sentiment analysis ---
async def analyze_sentiment(df: pd.DataFrame):
    with open("prompts/sentiment_analysis.txt", "r") as f:
        system_prompt = f.read()

    n = len(df)
    if "LLM_Response" not in df.columns:
        df["LLM_Response"] = [""] * len(df)

    first_col = df.columns[0]

    for i, txt in enumerate(df[first_col]):
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": str(txt)}
        ]
        try:
            response_stream = await fetch_recommendation(messages)
        except RateLimitError:
            raise HTTPException("Rate limit exceeded, please try again later.")

        result = []
        for token in response_stream:
            if hasattr(token, "choices") and token.choices:
                delta = token.choices[0].delta.content
                if delta:
                    result.append(delta)

        sentiment = re.findall(r"<sentiment>(.*?)</sentiment>", "".join(result).strip(), re.DOTALL)
        df.at[i, "LLM_Response"] = sentiment if sentiment else ""

    # insights
    response_counts = df["LLM_Response"].value_counts().to_dict()
    example_responses = df[[first_col, "LLM_Response"]].head(5)

    return df, response_counts, example_responses


def refresh_table(existing_df):
    global state_df, last_refresh
    state_df = fetch_data(existing_df=existing_df)
    last_refresh = time.time()
    if state_df.empty:
        return pd.DataFrame(), "⚠️ No data received", {}, pd.DataFrame()
    response_counts = (
        state_df["LLM_Response"].value_counts().to_dict()
        if "LLM_Response" in state_df.columns
        else {}
    )
    return state_df, f"✅ Refreshed {len(state_df)} rows", response_counts, state_df.head(5)


def run_sentiment(existing_df):
    global state_df
    if existing_df is None or existing_df.empty:
        return pd.DataFrame(), "⚠️ No data", {}, pd.DataFrame()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    df, counts, examples = loop.run_until_complete(analyze_sentiment(existing_df))
    state_df = df
    return df, "✅ Sentiment analysis complete", counts, examples

with gr.Blocks() as demo:
    gr.Markdown("# 📊 Sentiment Analysis Table App")

    with gr.Row():
        refresh_btn = gr.Button("🔄 Refresh Table")
        analyze_btn = gr.Button("🧠 Analyze Sentiment")

    with gr.Row():
        df_display = gr.Dataframe(value=state_df, interactive=True, wrap=True)
    
    status = gr.Label("Status messages here")
    chart = gr.BarPlot(x="sentiment", y="count", title="Sentiment Distribution")
    examples = gr.Dataframe(headers=["Text", "LLM_Response"], wrap=True)

    refresh_btn.click(
        refresh_table,
        inputs=[df_display],
        outputs=[df_display, status, chart, examples]
    )

    analyze_btn.click(
        run_sentiment,
        inputs=[df_display],
        outputs=[df_display, status, chart, examples]
    )

if __name__ == "__main__":
    demo.launch()
