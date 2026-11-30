import streamlit as st

from config import GROQ_API_KEY, TAVILY_API_KEY
from core.pipeline import check_text
from db import store
from ui.components import META, hero, summary_bar, verdict_card
from ui.styles import CSS

st.set_page_config(page_title="Claim Verifier", page_icon="🔎", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)

if not GROQ_API_KEY or not TAVILY_API_KEY:
    st.error("Missing API keys. Add GROQ_API_KEY and TAVILY_API_KEY to your .env file.")
    st.stop()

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
                f'{item["claim"][:60]}</div>',
                unsafe_allow_html=True,
            )


render_history()


hero()

text = st.text_area(
    "Claim or text to check",
    key="claim_input",
    height=130,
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
            res = check_text(text, use_cache=use_cache)
            st.session_state["results"] = res
            st.session_state["no_claims"] = not res
            status.update(label="Done", state="complete")
        except Exception as e:
            st.session_state["results"] = []
            st.session_state["no_claims"] = False
            error_msg = str(e)
            status.update(label="Something went wrong", state="error")
    if error_msg:
        st.error(error_msg[:600])
    render_history()


results = st.session_state.get("results", [])

if st.session_state.get("no_claims"):
    st.warning("No checkable factual claims were found in that text.")

if results:
    summary_bar(results)
    for i, r in enumerate(results):
        verdict_card(r, i)