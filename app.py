import html
import logging
import os

import streamlit as st

import config
from core.pipeline import check_text
from db import store
from ui.components import META, hero, summary_bar, verdict_card
from ui.styles import CSS

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

st.set_page_config(page_title="Claim Verifier", page_icon="🔎", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)

# Streamlit Cloud exposes secrets through st.secrets; copy them into config if .env is absent.
try:
    for _name in ("GROQ_API_KEY", "TAVILY_API_KEY"):
        if not getattr(config, _name) and _name in st.secrets:
            setattr(config, _name, st.secrets[_name])
except Exception:  # noqa: BLE001 - no secrets file locally is fine
    pass

if not config.GROQ_API_KEY or not config.TAVILY_API_KEY:
    st.error("Missing API keys. Add GROQ_API_KEY and TAVILY_API_KEY to your .env file "
             "(or to Streamlit secrets when deployed).")
    st.stop()

# The LLM client reads GROQ_API_KEY from the environment; the search client reads config.
os.environ.setdefault("GROQ_API_KEY", config.GROQ_API_KEY)

EXAMPLES = [
    "The capital of Australia is Sydney.",
    "The Pacific Ocean is the largest ocean on Earth.",
    "Humans use only 10 percent of their brains.",
]


def set_example(text: str):
    st.session_state["claim_input"] = text


with st.sidebar:
    st.markdown("### Settings")
    use_cache = st.toggle("Use SQLite cache", value=True)
    if st.button("Clear cache"):
        store.clear_cache()
        st.session_state["results"] = []
        st.session_state["no_claims"] = False
        st.session_state["total_claims"] = 0
        st.rerun()

    st.markdown("### Recent checks")
    history_slot = st.empty()


def render_history():
    with history_slot.container():
        items = store.get_history(10)
        if not items:
            st.caption("Nothing checked yet.")
        for item in items:
            icon = META[item["label"]][1]
            color = META[item["label"]][2]
            st.markdown(
                f'<div class="hist"><b style="color:{color}">{icon}</b>&nbsp; '
                f'{html.escape(item["claim"][:60])}</div>',
                unsafe_allow_html=True,
            )


render_history()


hero()

text = st.text_area(
    "Claim or text to check",
    key="claim_input",
    height=130,
    max_chars=config.MAX_INPUT_CHARS,
    label_visibility="collapsed",
    placeholder="Paste a claim or a paragraph",
)

chip_cols = st.columns(len(EXAMPLES))
for col, ex in zip(chip_cols, EXAMPLES):
    col.button(ex, on_click=set_example, args=(ex,), use_container_width=True)

go = st.button("Verify claims", type="primary", disabled=not text.strip())

if go:
    error_msg = None
    with st.status("Planning, researching and verifying...", expanded=False) as status:
        try:
            res, total = check_text(text, use_cache=use_cache)
            st.session_state["results"] = res
            st.session_state["total_claims"] = total
            st.session_state["no_claims"] = not res
            status.update(label="Done", state="complete")
        except Exception as e:  # noqa: BLE001 - shown to the user below
            st.session_state["results"] = []
            st.session_state["total_claims"] = 0
            st.session_state["no_claims"] = False
            error_msg = str(e)
            status.update(label="Something went wrong", state="error")
    if error_msg:
        st.error(error_msg[:600])
    render_history()


results = st.session_state.get("results", [])
total_claims = st.session_state.get("total_claims", 0)

if st.session_state.get("no_claims"):
    st.warning("No checkable factual claims were found in that text.")

if results:
    if total_claims > len(results):
        st.info(f"Found {total_claims} claims; checking the first {len(results)}. "
                "Paste the rest separately to check them.")
    summary_bar(results)
    for i, r in enumerate(results):
        verdict_card(r, i)