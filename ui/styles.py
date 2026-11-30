CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Fraunces:wght@600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 880px; padding-top: 2.2rem; padding-bottom: 4rem; }

/* ---------- hero ---------- */
.hero { text-align: center; margin: 1rem 0 1.6rem; }
.hero h1 {
  font-family: 'Fraunces', serif; font-size: 2.9rem; font-weight: 700;
  margin: 0; letter-spacing: -0.5px;
  background: linear-gradient(90deg, #a5b4fc, #6366f1 55%, #22d3ee);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero p { color: #9ca3af; font-size: 1.02rem; margin-top: .5rem; }

/* ---------- input ---------- */
.stTextArea textarea {
  background: #111827; border: 1px solid #1f2937; border-radius: 14px;
  font-size: 1rem; padding: 14px;
}
.stTextArea textarea:focus { border-color: #6366f1; box-shadow: 0 0 0 3px rgba(99,102,241,.25); }

/* ---------- buttons ---------- */
.stButton > button {
  border-radius: 10px; border: 1px solid #1f2937; background: #111827;
  color: #d1d5db; font-weight: 500; transition: all .15s ease;
}
.stButton > button:hover { border-color: #6366f1; color: #fff; transform: translateY(-1px); }
.stButton > button[kind="primary"] {
  background: linear-gradient(90deg, #6366f1, #8b5cf6); border: none; color: #fff;
  padding: .55rem 1.4rem;
}
.stButton > button[kind="primary"]:hover { filter: brightness(1.1); }

/* ---------- summary bar ---------- */
.sumwrap { margin: 1.6rem 0 1rem; }
.sumbar { display: flex; height: 10px; border-radius: 99px; overflow: hidden; background: #1f2937; }
.sumbar span { display: block; height: 100%; }
.sumlegend { display: flex; gap: 18px; margin-top: 8px; color: #9ca3af; font-size: .85rem; flex-wrap: wrap; }
.dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px; }

/* ---------- verdict card ---------- */
.vcard {
  background: #111827; border: 1px solid #1f2937; border-left: 5px solid var(--accent);
  border-radius: 14px; padding: 18px 20px 16px; margin-top: 1.1rem;
  box-shadow: 0 6px 20px rgba(0,0,0,.25);
}
.badge {
  display: inline-flex; align-items: center; gap: 6px; padding: 4px 12px;
  border-radius: 99px; font-size: .78rem; font-weight: 600; letter-spacing: .4px;
  text-transform: uppercase; color: var(--accent);
  background: color-mix(in srgb, var(--accent) 15%, transparent);
  border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent);
}
.claimtext { font-family: 'Fraunces', serif; font-size: 1.3rem; line-height: 1.4; margin: 12px 0 14px; color: #f3f4f6; }
.meter-row { display: flex; align-items: center; gap: 12px; }
.meter { flex: 1; height: 8px; border-radius: 99px; background: #1f2937; overflow: hidden; }
.meter > div { height: 100%; border-radius: 99px; background: var(--accent); }
.meter-label { color: #9ca3af; font-size: .82rem; min-width: 118px; text-align: right; }
.meta { color: #6b7280; font-size: .78rem; margin-top: 10px; }

/* ---------- tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 6px; }
.stTabs [data-baseweb="tab"] { padding: 6px 14px; border-radius: 8px; }

/* ---------- reasoning ---------- */
.reason { color: #d1d5db; line-height: 1.65; font-size: .96rem; }

/* ---------- sources ---------- */
.src {
  display: flex; align-items: center; gap: 12px; padding: 10px 12px; margin: 8px 0;
  background: #0f1523; border: 1px solid #1f2937; border-radius: 10px;
  text-decoration: none !important; transition: border-color .15s;
}
.src:hover { border-color: #6366f1; }
.src img { width: 22px; height: 22px; border-radius: 5px; }
.src-dom { color: #e5e7eb; font-weight: 500; font-size: .9rem; }
.src-url { color: #6b7280; font-size: .75rem; word-break: break-all; }

/* ---------- trace timeline ---------- */
.tl { border-left: 2px solid #1f2937; margin-left: 8px; padding-left: 18px; }
.tl-item { position: relative; margin: 0 0 14px; color: #d1d5db; font-size: .88rem; line-height: 1.5; }
.tl-item::before {
  content: ''; position: absolute; left: -25px; top: 6px; width: 10px; height: 10px;
  border-radius: 50%; background: #6366f1; box-shadow: 0 0 0 3px #0b0f19;
}
.tl-agent { font-weight: 600; color: #a5b4fc; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { background: #0d121f; border-right: 1px solid #1f2937; }
.hist { padding: 7px 0; border-bottom: 1px solid #1a2233; font-size: .85rem; color: #cbd5e1; }
</style>
"""