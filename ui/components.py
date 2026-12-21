import html
from urllib.parse import urlparse

import streamlit as st

META = {
    "supported": ("Supported", "✓", "#22c55e"),
    "contradicted": ("Contradicted", "✕", "#ef4444"),
    "not_enough_info": ("Not enough info", "?", "#f59e0b"),
}


def _domain(url: str) -> str:
    return urlparse(url).netloc.replace("www.", "") or url


def hero():
    st.markdown(
        '<div class="hero"><h1>Claim Verifier</h1>'
        "<p>Paste a claim or an article. Every claim is checked against live web "
        "evidence by a team of AI agents.</p></div>",
        unsafe_allow_html=True,
    )


def summary_bar(results: list[dict]):
    n = len(results)
    counts = {k: sum(r["label"] == k for r in results) for k in META}
    segs = "".join(
        f'<span style="width:{counts[k] / n * 100:.1f}%;background:{META[k][2]}"></span>'
        for k in META if counts[k]
    )
    legend = "".join(
        f'<div><span class="dot" style="background:{META[k][2]}"></span>'
        f"{META[k][0]}: <b>{counts[k]}</b></div>"
        for k in META
    )
    st.markdown(
        f'<div class="sumwrap"><div class="sumbar">{segs}</div>'
        f'<div class="sumlegend"><div><b>{n}</b> claim{"s" if n != 1 else ""}</div>{legend}</div></div>',
        unsafe_allow_html=True,
    )


def verdict_card(r: dict, idx: int):
    label, icon, color = META[r["label"]]
    pct = int(r["confidence"] * 100)
    meta = "Served from cache" if r.get("cached") else f"Checked in {r.get('latency_s', '?')}s"
    if r.get("second_pass"):
        meta += " · second pass used"

    st.markdown(
        f"""
        <div class="vcard" style="--accent:{color}">
          <span class="badge">{icon}&nbsp;{label}</span>
          <div class="claimtext">“{html.escape(r["claim"])}”</div>
          <div class="meter-row">
            <div class="meter"><div style="width:{pct}%"></div></div>
            <div class="meter-label">{pct}% model confidence</div>
          </div>
          <div class="meta">{meta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if r.get("error"):
        st.warning("This check failed (search or model error). Try again in a moment.")

    t1, t2, t3 = st.tabs(["Reasoning", f"Sources ({len(r['sources'])})", "Agent trace"])

    with t1:
        st.markdown(f'<div class="reason">{html.escape(r["reasoning"])}</div>',
                    unsafe_allow_html=True)

    with t2:
        if not r["sources"]:
            st.caption("No sources were cited for this verdict.")
        for url in r["sources"]:
            dom = _domain(url)
            st.markdown(
                f'<a class="src" href="{html.escape(url)}" target="_blank">'
                f'<img src="https://www.google.com/s2/favicons?domain={html.escape(dom)}&sz=32"/>'
                f'<div><div class="src-dom">{html.escape(dom)}</div>'
                f'<div class="src-url">{html.escape(url[:90])}</div></div></a>',
                unsafe_allow_html=True,
            )

    with t3:
        steps = r.get("trace", [])
        if not steps:
            st.caption("No agent trace available (agents off or the check failed).")
        else:
            items = ""
            for s in steps:
                head, _, rest = s.partition(":")
                items += (f'<div class="tl-item"><span class="tl-agent">{html.escape(head)}</span>'
                          f":{html.escape(rest)}</div>")
            st.markdown(f'<div class="tl">{items}</div>', unsafe_allow_html=True)