import streamlit as st
import pandas as pd
from pathlib import Path
from typing import List

from .search_engine import SearchEngine

BASE_DIR = Path(__file__).parents[1]
DATA_PATH = BASE_DIR / "data" / "tools.json"


def load_tools():
    return pd.read_json(DATA_PATH)


def explain_tool(row: dict, query: str) -> str:
    parts = []
    parts.append(f"Matches because it addresses: {row.get('problem_it_solves')}")
    tags = row.get('tags') or []
    if tags:
        parts.append(f"Relevant tags: {', '.join(tags[:5])}")
    parts.append(f"Typical use cases: {', '.join(row.get('typical_use_cases', [])[:3])}")
    return "\n\n".join(parts)


def run_app():
    st.set_page_config(page_title="Tri-Mode Tool Discovery", layout="wide")

    st.title("Tri-Mode Intelligent Tool Discovery Engine")

    tools_df = load_tools()
    categories = sorted(tools_df["category"].unique().tolist())
    platforms = sorted({p for sub in tools_df["platform"].tolist() for p in (sub if isinstance(sub, list) else [sub])})

    with st.sidebar:
        st.header("Filters & Settings")
        selected_categories = st.multiselect("Category", options=categories)
        selected_platforms = st.multiselect("Platform", options=platforms)
        top_n = st.slider("Top N results", min_value=1, max_value=20, value=5)
        mode = st.radio("Discovery Mode", options=["natural", "scenario", "error"], index=0)
        if st.button("Re-index DB"):
            se = SearchEngine()
            with st.spinner("Re-indexing embeddings and vector DB..."):
                se.reindex()
            st.success("Re-index complete")

    if 'history' not in st.session_state:
        st.session_state['history'] = []
    if 'compare' not in st.session_state:
        st.session_state['compare'] = []

    # Chat input
    with st.form(key='query_form', clear_on_submit=False):
        query = st.text_area("Describe your problem, scenario, or error:", height=120)
        submitted = st.form_submit_button("Discover Tools")

    if submitted and query:
        se = SearchEngine()
        results = se.search(query, mode=mode, top_n=top_n, category_filters=selected_categories or None, platform_filters=selected_platforms or None)
        st.session_state['history'].append({"query": query, "mode": mode, "results": results})

    # Reset / controls
    cols = st.columns([1, 1, 1, 1])
    if cols[0].button("Reset Chat"):
        st.session_state['history'] = []
        st.session_state['compare'] = []
    if cols[1].button("Clear Comparison"):
        st.session_state['compare'] = []

    # Show conversation history
    for turn in reversed(st.session_state['history']):
        st.subheader(f"Query ({turn['mode']})")
        st.write(turn['query'])
        res = turn['results']
        for r in res:
            with st.expander(f"{r['tool_name']} — {r['vendor']} (score: {r['score']:.3f})"):
                st.write(r['description'])
                st.write("Example scenario:")
                # Look up the full example and fields in tools json
                tool_row = tools_df[tools_df['tool_id'] == r['tool_id']]
                if not tool_row.empty:
                    tr = tool_row.iloc[0].to_dict()
                    st.write(tr.get('tool_description'))
                    st.write("Platform:", tr.get('platform'))
                    st.markdown("**Why this tool?**")
                    st.write(explain_tool(tr, turn['query']))
                # compare checkbox
                key = f"cmp_{r['tool_id']}"
                if st.checkbox("Add to comparison", key=key):
                    if r['tool_id'] not in st.session_state['compare']:
                        st.session_state['compare'].append(r['tool_id'])

    # Comparison table
    if st.session_state['compare']:
        st.header("Tool Comparison")
        cmp_df = tools_df[tools_df['tool_id'].isin(st.session_state['compare'])]
        display_cols = ["tool_name", "vendor", "category", "typical_use_cases", "supported_environments", "input_type", "output_type", "tags"]
        st.dataframe(cmp_df[display_cols].reset_index(drop=True))
