import json
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parent

# Ensure both the app folder, repo root, and common tool directories are importable.
for candidate in (
    APP_DIR,
    REPO_ROOT,
    APP_DIR / "tools",
    REPO_ROOT / "tools",
    APP_DIR / "src",
    REPO_ROOT / "src",
):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from config import OUTPUT_DIR  # noqa: E402
from geo_tools import save_catalog  # noqa: E402
from main import build_agent  # noqa: E402

st.set_page_config(
    page_title="GEO Single-Cell Discovery Agent",
    page_icon="🧬",
    layout="wide",
)


@st.cache_resource
def get_agent():
    agent = build_agent()
    if agent is None or not hasattr(agent, "run"):
        raise RuntimeError(
            "build_agent() in main.py did not return an Agent with .run()."
        )
    return agent


def _extract_response_text(response) -> str:
    if hasattr(response, "content") and response.content is not None:
        return str(response.content)
    return str(response)


def _load_catalog_dataframe(csv_path: Path):
    try:
        import pandas as pd

        return pd.read_csv(csv_path)
    except ModuleNotFoundError:
        return csv_path


st.title("🧬 GEO Single-Cell Discovery Agent")
st.markdown(
    """
    Discover and evaluate GEO single-cell RNA-seq datasets
    using an AI-powered research assistant.
    """
)

with st.sidebar:
    st.header("Search Settings")
    limit = st.slider(
        "Candidate GSE limit",
        min_value=5,
        max_value=100,
        value=25,
        step=5,
    )
    stream_output = st.checkbox("Stream agent response", value=False)
    show_raw_json = st.checkbox("Show saved JSON catalog", value=False)

    if st.button("Clear Results"):
        for key in ("last_output", "last_question"):
            st.session_state.pop(key, None)
        st.rerun()

try:
    agent = get_agent()
except Exception as exc:
    st.error(f"Failed to initialize agent from main.py: {exc}")
    st.stop()

st.subheader("Research Question")
question = st.text_area(
    "Enter your biological research question",
    placeholder=(
        "Find human pancreatic cancer scRNA-seq GEO studies "
        "comparing tumor and normal tissue"
    ),
    height=120,
)

if st.button("🔍 Search GEO", type="primary"):
    if not question.strip():
        st.warning("Please enter a research question.")
    else:
        prompt = (
            f"{question.strip()}\n\n"
            f"Use a candidate limit of {limit} when searching GEO, "
            "inspect promising GSE accessions, score them, and save the catalog."
        )

        st.subheader("Evaluation Summary")
        try:
            if stream_output:
                def stream_chunks():
                    for chunk in agent.run(prompt, stream=True):
                        content = getattr(chunk, "content", None)
                        if content:
                            yield str(content)

                output = st.write_stream(stream_chunks())
            else:
                with st.spinner("Agent is searching and evaluating GEO studies..."):
                    response = agent.run(prompt)
                    output = _extract_response_text(response)
                    st.markdown(output)

            st.session_state["last_output"] = output
            st.session_state["last_question"] = question.strip()
        except Exception as exc:
            st.error(f"Error running agent: {exc}")

if "last_output" in st.session_state:
    out_dir = Path(OUTPUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "study_catalog.csv"
    json_path = out_dir / "search_results.json"

    if csv_path.exists():
        st.subheader("Ranked Study Catalog")
        table_data = _load_catalog_dataframe(csv_path)
        st.dataframe(table_data, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "Download study_catalog.csv",
                data=csv_path.read_bytes(),
                file_name="study_catalog.csv",
                mime="text/csv",
            )
        if json_path.exists():
            with col2:
                st.download_button(
                    "Download search_results.json",
                    data=json_path.read_bytes(),
                    file_name="search_results.json",
                    mime="application/json",
                )
            if show_raw_json:
                st.json(json.loads(json_path.read_text(encoding="utf-8")))