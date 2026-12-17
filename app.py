import os
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="ডেঙ্গু আউটব্রেক সিমুলেটর | ঢাকা",
    page_icon="🦟",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ───────────────────────── ডিজাইন সিস্টেম ─────────────────────────
# একটাই সিএসএস ব্লক। রং: গভীর নেভি, টিল, উষ্ণ অ্যাম্বার।
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap');

:root{
  --bg:#060d1a; --bg2:#0b1628; --card:#0f1d33; --card2:#13243f; --line:#1e3354;
  --ink:#e6edf7; --muted:#8aa0bf; --teal:#2dd4bf; --cyan:#22d3ee; --amber:#fbbf24;
  --red:#f87171; --green:#4ade80; --violet:#a78bfa;
}
html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, select{
  font-family:'Hind Siliguri','Inter',system-ui,-apple-system,'Segoe UI',sans-serif !important;
}
.stApp{
  background:
    radial-gradient(1000px 520px at 6% -10%, rgba(45,212,191,.13), transparent 60%),
    radial-gradient(900px 560px at 100% 0%, rgba(99,102,241,.14), transparent 60%),
    linear-gradient(180deg,var(--bg),var(--bg2)) !important;
  color:var(--ink);
}
.stApp:before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;opacity:.5;
  background-image:linear-gradient(rgba(45,212,191,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(45,212,191,.05) 1px,transparent 1px);
  background-size:46px 46px;mask-image:radial-gradient(ellipse at 50% 0%,#000 30%,transparent 75%);}
.block-container{max-width:1240px;padding-top:1rem;padding-bottom:4rem;position:relative;z-index:1;}
h1,h2,h3,h4,h5{color:#f1f5f9 !important;letter-spacing:-.01em;font-weight:700;}
h2{border-bottom:1px solid var(--line);padding-bottom:.35rem;margin-top:1.4rem;}
p, li, label, .stMarkdown, [data-testid="stCaptionContainer"]{color:var(--ink);line-height:1.75;}
[data-testid="stCaptionContainer"]{color:var(--muted) !important;}
hr{border-color:var(--line) !important;}

/* ধীর ভাসমান আলো */
.orb{position:fixed;border-radius:50%;filter:blur(90px);opacity:.28;pointer-events:none;z-index:0;}
.orb.a{width:360px;height:360px;background:#14b8a6;top:10%;left:-8%;animation:drift1 28s ease-in-out infinite;}
.orb.b{width:440px;height:440px;background:#6366f1;bottom:-10%;right:-8%;animation:drift2 34s ease-in-out infinite;}
@keyframes drift1{0%,100%{transform:translate(0,0)}50%{transform:translate(70px,50px)}}
@keyframes drift2{0%,100%{transform:translate(0,0)}50%{transform:translate(-80px,-40px)}}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}
.block-container > div{animation:fadeUp .55s ease both;}
@media (prefers-reduced-motion: reduce){ .orb,.block-container > div,.live i{animation:none !important;} }

/* হিরো */
.hero{background:linear-gradient(120deg,rgba(19,36,63,.95),rgba(15,29,51,.95));
  border:1px solid var(--line);border-radius:20px;padding:26px 30px;margin-bottom:16px;
  box-shadow:0 20px 50px rgba(0,0,0,.45), inset 0 0 0 1px rgba(45,212,191,.08);position:relative;overflow:hidden;}
.hero:after{content:"";position:absolute;right:-70px;top:-70px;width:280px;height:280px;border-radius:50%;
  background:radial-gradient(circle,rgba(45,212,191,.28),transparent 70%);}
.hero h1{margin:0 0 6px 0;font-size:2rem;background:linear-gradient(90deg,#f8fafc,#5eead4);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.hero p{color:var(--muted);margin:0;font-size:1rem;line-height:1.65;max-width:780px;}
.live{display:inline-flex;align-items:center;gap:8px;background:rgba(45,212,191,.1);border:1px solid rgba(45,212,191,.35);
  color:var(--teal);padding:3px 12px;border-radius:999px;font-size:.78rem;margin-bottom:12px;letter-spacing:.05em;}
.live i{width:8px;height:8px;border-radius:50%;background:var(--teal);animation:blink 1.6s infinite;}

/* মেট্রিক, কার্ড */
[data-testid="stMetric"]{background:linear-gradient(160deg,var(--card2),var(--card));border:1px solid var(--line);
  border-top:3px solid var(--teal);border-radius:14px;padding:14px 16px;box-shadow:0 8px 24px rgba(0,0,0,.35);}
[data-testid="stMetricLabel"]{color:var(--muted) !important;font-weight:600;}
[data-testid="stMetricValue"]{color:#f8fafc !important;font-weight:700;}
.card{background:linear-gradient(160deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:16px;
  padding:18px 20px;box-shadow:0 8px 24px rgba(0,0,0,.3);height:100%;}
.card h4{margin:0 0 8px 0;color:#f1f5f9 !important;}
.card li, .card p{color:var(--ink);}
.pill{display:inline-block;padding:2px 10px;border-radius:999px;font-size:.76rem;font-weight:600;
  background:rgba(34,211,238,.1);color:var(--cyan);border:1px solid rgba(34,211,238,.35);}
.pill.r{background:rgba(248,113,113,.1);color:var(--red);border-color:rgba(248,113,113,.4);}
.pill.a{background:rgba(251,191,36,.1);color:var(--amber);border-color:rgba(251,191,36,.4);}
.pill.g{background:rgba(74,222,128,.1);color:var(--green);border-color:rgba(74,222,128,.4);}

/* ড্যাশবোর্ডের সংকেত বার */
.kpi{background:linear-gradient(160deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:14px;padding:14px 16px;
  box-shadow:0 8px 24px rgba(0,0,0,.35);position:relative;overflow:hidden;}
.kpi .l{color:var(--muted);font-size:.8rem;font-weight:600;letter-spacing:.03em;}
.kpi .v{color:#f8fafc;font-size:1.9rem;font-weight:700;line-height:1.15;}
.kpi .d{font-size:.8rem;margin-top:2px;}
.kpi.ok{border-top:3px solid var(--green);} .kpi.warn{border-top:3px solid var(--amber);} .kpi.bad{border-top:3px solid var(--red);}
.kpi .d.ok{color:var(--green);} .kpi .d.warn{color:var(--amber);} .kpi .d.bad{color:var(--red);}
.gauge{height:8px;background:#0a1425;border-radius:999px;overflow:hidden;margin-top:8px;border:1px solid var(--line);}
.gauge b{display:block;height:100%;border-radius:999px;background:linear-gradient(90deg,var(--teal),var(--amber),var(--red));}

/* বোতাম */
.stButton>button, .stDownloadButton>button{
  background:linear-gradient(90deg,#0d9488,#0891b2) !important;color:#ecfeff !important;border:1px solid rgba(45,212,191,.5) !important;
  border-radius:10px !important;font-weight:600 !important;padding:.5rem 1.25rem !important;
  box-shadow:0 0 18px rgba(45,212,191,.18);transition:transform .15s, box-shadow .15s;}
.stButton>button:hover, .stDownloadButton>button:hover{transform:translateY(-1px);box-shadow:0 0 26px rgba(45,212,191,.4);}
.stButton>button:disabled{background:#16253d !important;color:#5b7191 !important;border-color:var(--line) !important;box-shadow:none;}

/* ট্যাব */
button[data-baseweb="tab"]{font-weight:600;font-size:1rem;color:var(--muted);}
button[data-baseweb="tab"][aria-selected="true"]{color:var(--teal);}
div[data-baseweb="tab-highlight"]{background:var(--teal) !important;}
div[data-baseweb="tab-border"]{background:var(--line) !important;}

/* ইনপুট */
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, textarea, .stNumberInput input{
  background:#0a1527 !important;border-color:var(--line) !important;color:var(--ink) !important;}
[data-testid="stExpander"]{background:var(--card);border:1px solid var(--line);border-radius:12px;}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;}

/* সাইডবার */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#050b16,#0a1527);border-right:1px solid var(--line);}
[data-testid="stSidebar"] *{color:#cbd5e1;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{color:#fff !important;border:none;}
[data-testid="stSidebar"] [data-testid="stFileUploader"] section{background:rgba(255,255,255,.04);border:1px dashed rgba(45,212,191,.4);}

/* ওয়ার্ড কার্ড */
.ward{background:linear-gradient(160deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:14px;padding:12px 14px;
  margin-bottom:6px;border-top:4px solid var(--green);}
.ward.hot{border-top-color:var(--red);box-shadow:0 0 22px rgba(248,113,113,.15);} .ward.mid{border-top-color:var(--amber);}
.ward .n{font-weight:700;color:#f1f5f9;font-size:1.05rem;}
.ward .c{font-size:1.6rem;font-weight:700;color:#fff;line-height:1.1;}
.ward .s{color:var(--muted);font-size:.82rem;}

/* জীবনচক্র */
.stage{display:inline-block;text-align:center;margin:6px;padding:12px 18px;background:linear-gradient(160deg,var(--card2),var(--card));
  border:1px solid var(--line);border-radius:14px;vertical-align:middle;min-width:120px;color:var(--ink);}
.stage .e{font-size:34px;display:block;animation:hop 2.6s ease-in-out infinite;}
.stage b{color:#f1f5f9;}
.arrow{font-size:22px;color:var(--teal);display:inline-block;vertical-align:middle;}
@keyframes hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}

/* কেস স্টাডি টাইমলাইন */
.tl{border-left:2px solid var(--line);margin-left:8px;padding-left:18px;}
.tl .ev{position:relative;margin-bottom:16px;}
.tl .ev:before{content:"";position:absolute;left:-26px;top:6px;width:12px;height:12px;border-radius:50%;background:var(--teal);box-shadow:0 0 12px var(--teal);}
.tl .y{color:var(--teal);font-weight:700;font-size:.95rem;}
.tl .t{color:#f1f5f9;font-weight:700;}
.tl .x{color:var(--muted);font-size:.92rem;}

.footer{margin-top:40px;padding:18px 0;border-top:1px solid var(--line);color:var(--muted);font-size:.85rem;text-align:center;}
</style>
<div class="orb a"></div><div class="orb b"></div>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ───────────────────────── ধ্রুবক ও ডেটা ─────────────────────────
WEEKS = 12
# খরচ লাখ টাকায়, প্রতি ওয়ার্ডে প্রতি সপ্তাহে
COST = {"ফগিং": 2.0, "লার্ভা অভিযান": 3.5, "সচেতনতা প্রচার": 1.0}
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")

def bn(x):
    return str(x).translate(BN)

def lakh(x):
    t = f"{x:.1f}".rstrip("0").rstrip(".")
    return bn(t) + " লাখ টাকা"

DEFAULT = pd.DataFrame({
    "ward": ["মিরপুর", "মোহাম্মদপুর", "ধানমন্ডি", "বাড্ডা", "যাত্রাবাড়ী"],
    "cases": [12, 9, 6, 15, 18],
    "population": [90000, 70000, 60000, 80000, 100000],
})
COORDS = {
    "মিরপুর": (23.8223, 90.3654), "মোহাম্মদপুর": (23.7662, 90.3589),
    "ধানমন্ডি": (23.7461, 90.3742), "বাড্ডা": (23.7806, 90.4265),
    "যাত্রাবাড়ী": (23.7104, 90.4344),
}

# ───────────────────────── শিক্ষক প্যানেল ─────────────────────────
with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", width="stretch")
    st.markdown("## ⚙️ শিক্ষক প্যানেল")
    st.caption("এখান থেকে সিমুলেশনের শর্ত ঠিক করুন। বদলালে নিচের বোতামে নতুন করে শুরু করুন।")

    with st.expander("💰 বাজেট ও হাসপাতাল", expanded=True):
        budget0 = st.slider("সাপ্তাহিক বাজেট (লাখ টাকা)", 3.0, 15.0, 8.0, 0.5,
                            help="পাঁচটি ওয়ার্ড মিলিয়ে প্রতি সপ্তাহে মোট যত খরচ করা যাবে।")
        cap0 = st.slider("হাসপাতালের সাপ্তাহিক ধারণক্ষমতা (রোগী)", 100, 1000, 400, 50,
                         help="এর বেশি রোগী হলে হাসপাতাল ভরে যায়, মৃত্যুঝুঁকি তিন গুণ হয়।")
    with st.expander("🦠 রোগের পরিস্থিতি", expanded=False):
        r0 = st.slider("সংক্রমণের হার (R)", 1.1, 1.8, 1.4, 0.05,
                       help="একজন রোগী গড়ে কতজনকে সংক্রমিত করছে। ১ এর বেশি মানে আউটব্রেক বাড়ছে।")
        rain0 = st.checkbox("৫ থেকে ৭ সপ্তাহে ভারী বৃষ্টি", True)
        flood0 = st.checkbox("৯ম সপ্তাহে হঠাৎ বন্যা (জলাবদ্ধতা)", False,
                             help="বন্যায় পানি জমে প্রজননস্থান বাড়ে, আর মানুষ ভিড় করে আশ্রয়কেন্দ্রে। R সাময়িক বাড়ে।")

    with st.expander("📂 নিজের এলাকার ডেটা", expanded=False):
        st.caption("একটি সিএসভি ফাইল দিন। কলামের নাম হুবহু এই তিনটি: ward, cases, population।")
        sample = pd.DataFrame({"ward": ["ওয়ার্ড ক", "ওয়ার্ড খ"], "cases": [10, 14], "population": [50000, 65000]})
        st.download_button("⬇️ নমুনা সিএসভি নামান", sample.to_csv(index=False).encode("utf-8-sig"),
                           "sample_wards.csv", mime="text/csv")
        up = st.file_uploader("সিএসভি ফাইল বেছে নিন", type="csv", label_visibility="collapsed")

    restart = st.button("🔄 নতুন করে শুরু", width="stretch")

df = DEFAULT
if up is not None:
    try:
        tmp = pd.read_csv(up)
        if {"ward", "cases", "population"} <= set(tmp.columns) and len(tmp) > 0:
            df = tmp[["ward", "cases", "population"]].copy()
            df["ward"] = df["ward"].astype(str)
            st.sidebar.success(f"{bn(len(df))}টি ওয়ার্ডের ডেটা লোড হয়েছে।")
        else:
            st.sidebar.error("কলামের নাম ward, cases, population হতে হবে।")
    except Exception:
        st.sidebar.error("ফাইলটি পড়া গেল না। নমুনা ফাইলের মতো করে আবার চেষ্টা করুন।")

# ───────────────────────── সিমুলেশন মডেল ─────────────────────────
def init():
    st.session_state.g = dict(
        week=1,
        cases={w: float(c) for w, c in zip(df.ward, df.cases)},
        larvae={w: 0.0 for w in df.ward},
        aware={w: 0.0 for w in df.ward},
        hist=[], log=[], deaths=0.0, spent=0.0,
        p=dict(budget=budget0, r=r0, rain=rain0, cap=cap0, flood=flood0),
    )

if "g" not in st.session_state or restart:
    init()
g = st.session_state.g
p = g["p"]

def bump(wk):
    b = 0.2 if (p["rain"] and 5 <= wk <= 7) else 0.0
    if p.get("flood") and 9 <= wk <= 10:
        b += 0.25
    return b

def baseline():
    c = {w: float(x) for w, x in zip(df.ward, df.cases)}
    out = []
    for wk in range(1, WEEKS + 1):
        tot = sum(c.values())
        out.append(tot)
        c = {w: v * (p["r"] + bump(wk)) + 0.03 * (tot - v) for w, v in c.items()}
    return out

def step(plan, cost):
    wk = g["week"]
    tot = sum(g["cases"].values())
    g["hist"].append({"সপ্তাহ": wk, **{w: round(c) for w, c in g["cases"].items()}})
    new = {}
    for w, c in g["cases"].items():
        acts = plan[w]
        g["larvae"][w] = min(0.4, g["larvae"][w] * 0.95 + (0.12 if "লার্ভা অভিযান" in acts else 0))
        g["aware"][w] = min(0.15, g["aware"][w] * 0.9 + (0.05 if "সচেতনতা প্রচার" in acts else 0))
        fog = 0.06 if "ফগিং" in acts else 0
        r = max(0.5, p["r"] + bump(wk) - g["larvae"][w] - g["aware"][w] - fog)
        new[w] = c * r + 0.03 * (tot - c)
    cfr = 0.005 if tot <= p["cap"] else 0.015
    g["deaths"] += tot * cfr
    g["spent"] += cost
    g["log"].append({"সপ্তাহ": wk, "মোট কেস": round(tot), "খরচ (লাখ টাকা)": cost,
                     "হাসপাতাল ভরা": tot > p["cap"],
                     "সিদ্ধান্ত": "; ".join(f"{w}: {', '.join(a) or 'কিছু না'}" for w, a in plan.items())})
    g["cases"] = new
    g["week"] += 1

# ───────────────────────── হিরো ─────────────────────────
st.markdown("""
<div class="hero">
  <span class="tag">জনস্বাস্থ্য সিমুলেশন ল্যাব</span>
  <h1>🦟 ঢাকার ডেঙ্গু আউটব্রেক সিমুলেটর</h1>
  <p>সীমিত বাজেট, বৃষ্টির মৌসুম আর ভরে ওঠা হাসপাতাল। বারো সপ্তাহে একজন স্বাস্থ্য কর্মকর্তা হিসেবে আপনার সিদ্ধান্তই ঠিক করবে কত প্রাণ বাঁচবে।</p>
</div>
""", unsafe_allow_html=True)

T_SIM, T_MAP, T_LEARN, T_BD, T_CASE, T_QUIZ, T_ABOUT = st.tabs([
    "🎮 সিমুলেশন", "🗺️ ম্যাপ ও ফল", "🦠 ডেঙ্গু জানুন", "🇧🇩 বাংলাদেশের ইতিহাস",
    "🔬 আউটব্রেক তদন্ত", "📝 কুইজ", "📘 পদ্ধতি",
])

# ───────────────────────── ১. সিমুলেশন ─────────────────────────
with T_SIM:
    if g["week"] <= WEEKS:
        wk = g["week"]
        tot = sum(g["cases"].values())
        load = tot / p["cap"]
        lvl = "ok" if load < 0.7 else "warn" if load <= 1 else "bad"
        lvl_t = {"ok": "নিয়ন্ত্রণে", "warn": "সতর্কতা", "bad": "সংকট"}[lvl]
        prev = sum(g["hist"][-1][w] for w in df.ward) if g["hist"] else tot
        trend = tot / prev if prev else 1
        tl = "bad" if trend > 1.15 else "warn" if trend > 1.0 else "ok"
        tt = {"bad": "দ্রুত বাড়ছে", "warn": "ধীরে বাড়ছে", "ok": "কমছে"}[tl]
        left = p["budget"] * (WEEKS - wk + 1)
        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(f'<div class="kpi ok"><div class="l">সপ্তাহ</div><div class="v">{bn(wk)} / {bn(WEEKS)}</div>'
                    f'<div class="gauge"><b style="width:{100 * (wk - 1) / WEEKS:.0f}%"></b></div></div>', unsafe_allow_html=True)
        k2.markdown(f'<div class="kpi {tl}"><div class="l">এই সপ্তাহের কেস</div><div class="v">{bn(int(tot))}</div>'
                    f'<div class="d {tl}">{tt}</div></div>', unsafe_allow_html=True)
        k3.markdown(f'<div class="kpi {lvl}"><div class="l">হাসপাতালের চাপ</div><div class="v">{bn(int(100 * load))}%</div>'
                    f'<div class="d {lvl}">{lvl_t}</div>'
                    f'<div class="gauge"><b style="width:{min(100, 100 * load):.0f}%"></b></div></div>', unsafe_allow_html=True)
        k4.markdown(f'<div class="kpi warn"><div class="l">আনুমানিক মৃত্যু</div><div class="v">{bn(int(g["deaths"]))}</div>'
                    f'<div class="d warn">ব্যয় হয়েছে {lakh(g["spent"])}</div></div>', unsafe_allow_html=True)
        if bump(wk) >= 0.25 and p.get("flood") and 9 <= wk <= 10:
            st.error("🌊 বন্যা চলছে। জলাবদ্ধতায় প্রজননস্থান বেড়েছে, আর আশ্রয়কেন্দ্রে ভিড় বাড়ছে।")
        elif bump(wk) > 0:
            st.warning("🌧️ ভারী বৃষ্টি চলছে। জমা পানিতে মশার প্রজনন বাড়ছে।")
        if tot > p["cap"]:
            st.error("🏥 হাসপাতাল ভরে গেছে। মৃত্যুর ঝুঁকি এখন তিন গুণ।")

        st.subheader(f"সপ্তাহ {bn(wk)}: প্রতি ওয়ার্ডের জন্য ব্যবস্থা বেছে নিন")
        st.caption(
            f"সাপ্তাহিক বাজেট {lakh(p['budget'])}। প্রতি ওয়ার্ডে খরচ: "
            f"ফগিং {lakh(COST['ফগিং'])}, লার্ভা অভিযান {lakh(COST['লার্ভা অভিযান'])}, "
            f"সচেতনতা প্রচার {lakh(COST['সচেতনতা প্রচার'])}।"
        )
        pops = dict(zip(df.ward, df.population))
        rate = {w: 10000 * g["cases"][w] / pops[w] for w in df.ward}
        top = max(rate.values()) or 1
        cols = st.columns(len(df))
        plan = {}
        for col, w in zip(cols, df.ward):
            cls = "hot" if rate[w] >= 0.8 * top else "mid" if rate[w] >= 0.5 * top else ""
            with col:
                st.markdown(
                    f'<div class="ward {cls}"><div class="n">{w}</div>'
                    f'<div class="c">{bn(int(g["cases"][w]))}</div>'
                    f'<div class="s">১০ হাজারে {bn(f"{rate[w]:.1f}")} জন</div></div>',
                    unsafe_allow_html=True)
                plan[w] = st.multiselect("ব্যবস্থা", list(COST), key=f"{w}_{wk}",
                                         label_visibility="collapsed", placeholder="ব্যবস্থা বাছুন")
        cost = sum(COST[a] for acts in plan.values() for a in acts)
        over = cost > p["budget"] + 1e-9
        st.progress(min(1.0, cost / p["budget"]))
        (st.error if over else st.info)(f"মোট খরচ: {lakh(cost)} / {lakh(p['budget'])}" + ("  (বাজেট ছাড়িয়ে গেছে)" if over else ""))
        if st.button("✅ সপ্তাহ শেষ করুন", disabled=over):
            step(plan, cost)
            st.rerun()
        if g["hist"]:
            st.markdown("##### এ পর্যন্ত কেসের গতি")
            st.line_chart(pd.DataFrame(g["hist"]).set_index("সপ্তাহ"))
    else:
        mine = [sum(v for k, v in h.items() if k != "সপ্তাহ") for h in g["hist"]]
        base = baseline()
        averted = sum(base) - sum(mine)
        ratio = averted / sum(base)
        grade = "A" if ratio > 0.6 else "B" if ratio > 0.4 else "C" if ratio > 0.2 else "D"
        st.success("🏁 বারো সপ্তাহ শেষ। আপনার রিপোর্ট নিচে।")
        a, b, c, d = st.columns(4)
        a.metric("মোট কেস", bn(int(sum(mine))))
        b.metric("আটকানো কেস", bn(int(averted)))
        c.metric("আনুমানিক মৃত্যু", bn(int(g["deaths"])))
        d.metric("গ্রেড", grade)
        st.write(f"মোট খরচ {lakh(g['spent'])}। প্রতি এক লাখ টাকায় আটকানো কেস প্রায় "
                 f"{bn(int(averted / max(g['spent'], 0.1)))}টি।")
        st.markdown("##### আপনার সিদ্ধান্ত বনাম কিছু না করলে")
        st.line_chart(pd.DataFrame({"আপনার সিদ্ধান্তে": mine, "কিছু না করলে": base}, index=range(1, WEEKS + 1)))
        logdf = pd.DataFrame(g["log"])
        st.dataframe(logdf, width="stretch", hide_index=True)
        st.download_button("⬇️ ফলাফল ডাউনলোড (সিএসভি)", logdf.to_csv(index=False).encode("utf-8-sig"), "result.csv")
        if st.button("🔄 আবার খেলুন"):
            init()
            st.rerun()

    st.markdown("### 📊 বিশ্লেষণ")
    if g["hist"]:
        h = pd.DataFrame(g["hist"]).set_index("সপ্তাহ")
        x1, x2 = st.columns(2)
        with x1:
            st.caption("ওয়ার্ড ধরে সাপ্তাহিক কেস")
            st.area_chart(h)
        with x2:
            st.caption("বর্তমান কেস, ওয়ার্ড অনুযায়ী")
            st.bar_chart(pd.Series({w: round(c) for w, c in g["cases"].items()}))
        with st.expander("সম্পূর্ণ ডেটা টেবিল"):
            st.dataframe(h, width="stretch")
    else:
        st.info("অন্তত এক সপ্তাহ খেললে এখানে বিশ্লেষণ দেখা যাবে।")

# ───────────────────────── ২. ম্যাপ ও ফল ─────────────────────────
with T_MAP:
    st.header("🗺️ ঢাকার ম্যাপ ও অর্জন")
    st.caption("বৃত্তের আকার দেখায় এখন কোন ওয়ার্ডে কেস বেশি।")
    rows = [{"ward": w, "lat": COORDS[w][0], "lon": COORDS[w][1], "size": max(c, 1) * 8}
            for w, c in g["cases"].items() if w in COORDS]
    m1, m2 = st.columns([3, 2])
    with m1:
        if rows:
            st.map(pd.DataFrame(rows), latitude="lat", longitude="lon", size="size", color="#0f766e")
        else:
            st.info("আপনার আপলোড করা ওয়ার্ডগুলোর স্থানাঙ্ক জানা নেই, তাই ম্যাপ দেখানো যাচ্ছে না। নিচের তালিকা দেখুন।")
    with m2:
        load = sum(g["cases"].values()) / p["cap"]
        st.markdown("##### 🏥 হাসপাতালের ভরার মাত্রা")
        st.progress(min(1.0, load))
        st.caption(f"ব্যবহার {bn(int(100 * load))}%")
        st.markdown("##### ওয়ার্ড অনুযায়ী কেস")
        st.dataframe(pd.DataFrame({"ওয়ার্ড": list(g["cases"]), "কেস": [int(v) for v in g["cases"].values()]}),
                     hide_index=True, width="stretch")

    st.subheader("🏅 আপনার অর্জন")
    if g["week"] > WEEKS:
        larva_count = sum(e["সিদ্ধান্ত"].count("লার্ভা অভিযান") for e in g["log"])
        never_full = not any(e["হাসপাতাল ভরা"] for e in g["log"])
        saver = g["spent"] < 0.7 * p["budget"] * WEEKS
        got = False
        if larva_count >= 10:
            st.success("🛡️ লার্ভা যোদ্ধা: উৎসেই মশা থামিয়েছেন।"); got = True
        if never_full:
            st.success("🏥 হাসপাতাল রক্ষক: একবারও হাসপাতাল ভরেনি।"); got = True
        if saver:
            st.success("💰 মিতব্যয়ী: বাজেটের ত্রিশ শতাংশ বাঁচিয়েছেন।"); got = True
        if not got:
            st.info("এবার কোনো ব্যাজ মেলেনি। আবার খেলুন, লার্ভা অভিযান আগেভাগে দিলে ফল ভালো হয়।")
    else:
        st.info("বারো সপ্তাহ শেষ করলে এখানে আপনার ব্যাজ দেখা যাবে।")

# ───────────────────────── ৩. ডেঙ্গু জানুন ─────────────────────────
with T_LEARN:
    st.header("🦠 ডেঙ্গু: ছড়ানো, রোগ, চিকিৎসা ও প্রতিরোধ")
    st.markdown("""
<div>
<div class="stage"><span class="e">🥚</span><b>ডিম</b><br>পানির কিনারায়</div>
<span class="arrow">➜</span>
<div class="stage"><span class="e" style="animation-delay:.3s">🐛</span><b>লার্ভা</b><br>পানিতে ভাসে</div>
<span class="arrow">➜</span>
<div class="stage"><span class="e" style="animation-delay:.6s">🫧</span><b>পিউপা</b><br>বড় হওয়ার ধাপ</div>
<span class="arrow">➜</span>
<div class="stage"><span class="e" style="animation-delay:.9s">🦟</span><b>পূর্ণ মশা</b><br>উড়ে কামড়ায়</div>
</div>
""", unsafe_allow_html=True)
    st.caption("গরমে এই পুরো চক্র প্রায় এক থেকে দেড় সপ্তাহে শেষ হতে পারে। তাই সপ্তাহে একবার জমা পানি ফেললে লার্ভা মশা হওয়ার আগেই শেষ হয়। ডিম শুকনো অবস্থায়ও মাসের পর মাস টিকে থাকতে পারে, তাই পাত্র শুধু খালি নয়, ঘষে ধুতে হয়।")

    a, b = st.columns(2)
    with a:
        st.markdown("""<div class="card"><h4>ঝুঁকির কারণ</h4>

- **ঘনবসতি:** অল্প জায়গায় বেশি মানুষ, তাই সংক্রমণ দ্রুত ছড়ায়।
- **আটকে যাওয়া ড্রেন:** বর্ষায় পানি জমে থাকে।
- **নির্মাণস্থল:** খোলা জায়গায় পানি জমে, মশা ডিম পাড়ে।
- **টব, পুরনো টায়ার, ডাবের খোসা:** ছোট পাত্রেও এডিস প্রজনন করে।
- **বৃষ্টির পরের সপ্তাহগুলো:** কেস বাড়ার সবচেয়ে ঝুঁকিপূর্ণ সময়।
</div>""", unsafe_allow_html=True)
    with b:
        st.markdown("""<div class="card"><h4>কার কী দায়িত্ব</h4>

- **সিটি করপোরেশন:** ড্রেন পরিষ্কার, লার্ভা জরিপ, ফগিং।
- **স্বাস্থ্য বিভাগ:** কেস নজরদারি, হাসপাতাল প্রস্তুতি।
- **বাড়ির মালিক ও নির্মাণ প্রতিষ্ঠান:** নিজের চত্বরে জমা পানি সরানো।
- **সাধারণ মানুষ:** সপ্তাহে একবার পাত্র খালি করা, জ্বর হলে দ্রুত ডাক্তার।
</div>""", unsafe_allow_html=True)

    d1, d2, d3 = st.tabs(["🔄 কীভাবে ছড়ায়", "🩺 রোগ ও চিকিৎসা", "🏠 বাড়ির ঝুঁকি স্ক্যানার"])

    with d1:
        st.markdown("""
**ছড়ানোর চক্র**
1. সংক্রমিত মানুষকে এডিস মশা কামড়ায় এবং ভাইরাস নেয়।
2. মশার শরীরে ভাইরাস বাড়তে প্রায় এক থেকে দেড় সপ্তাহ লাগে।
3. ওই মশা অন্য সুস্থ মানুষকে কামড়ালে ভাইরাস ছড়ায়।
4. ডেঙ্গু সরাসরি মানুষ থেকে মানুষে ছোঁয়ায় ছড়ায় না, মশাই বাহক।

**জানা দরকার**
- এডিস মশা মূলত দিনে কামড়ায়, ভোর আর বিকেলে বেশি।
- ডেঙ্গু ভাইরাসের চারটি ধরন আছে। একটিতে আক্রান্ত হলে সেই ধরনের বিরুদ্ধে দীর্ঘস্থায়ী সুরক্ষা মেলে, কিন্তু অন্য ধরনে দ্বিতীয়বার আক্রান্ত হলে জটিলতার ঝুঁকি বাড়ে।
- জ্বর থাকা রোগী মশারির ভেতরে থাকলে মশা তাঁকে কামড়ে ভাইরাস ছড়াতে পারে না। এতে আউটব্রেকও ধীর হয়।
""")
        st.subheader("🎯 শৃঙ্খল ভাঙার খেলা")
        st.write("শৃঙ্খল: জমা পানি ➜ লার্ভা ➜ সংক্রমিত মশা ➜ কামড় ➜ রোগ ➜ হাসপাতালে ভর্তি ➜ মৃত্যু")
        brk = st.radio("কোন ধাপে বাধা দিলে সবচেয়ে কম খরচে সবচেয়ে বেশি মানুষ বাঁচবে?",
                       ["জমা পানি", "সংক্রমিত মশা (ফগিং)", "রোগ (চিকিৎসা)", "হাসপাতালে ভর্তি"],
                       index=None, key="brk")
        if brk == "জমা পানি":
            st.success("ঠিক। শুরুতেই থামালে বাকি সব ধাপই আসে না। এটাকে বলে উৎস নিয়ন্ত্রণ।")
        elif brk == "সংক্রমিত মশা (ফগিং)":
            st.warning("কিছুটা কাজে আসে, কিন্তু শুধু উড়ন্ত মশা মরে। লার্ভা থেকে যায়, তাই কয়েক দিনেই আবার মশা আসে।")
        elif brk == "রোগ (চিকিৎসা)":
            st.info("চিকিৎসা প্রাণ বাঁচায়, কিন্তু রোগ হওয়া আটকায় না, আর এর খরচও বেশি।")
        elif brk:
            st.info("সময়মতো ভর্তি জরুরি, কিন্তু এটা অনেক দেরির ধাপ। তার আগেই বহু ধাপ থামানো যেত।")

    with d2:
        st.subheader("📅 রোগের দিনগুলো")
        day = st.slider("জ্বর শুরুর কত দিন পর?", 1, 10, 1)
        if day <= 3:
            st.warning("🌡️ জ্বরের পর্যায়: হঠাৎ উচ্চ জ্বর, মাথাব্যথা, চোখের পেছনে ব্যথা, গায়ে হাতে ব্যথা। বিশ্রাম আর প্রচুর তরল দরকার।")
        elif day <= 6:
            st.error("⚠️ সংকটকাল: জ্বর কমে এলেও এটাই সবচেয়ে ঝুঁকির সময়। অনেকে ভাবেন সেরে গেছে, অথচ এখনই অবস্থা খারাপ হতে পারে। বিপদচিহ্ন খুঁজুন।")
        else:
            st.success("🌱 সেরে ওঠার পর্যায়: ক্ষুধা ফিরে আসে, দুর্বলতা থাকে। বিশ্রাম চালিয়ে যান।")

        e1, e2 = st.columns(2)
        with e1:
            st.subheader("🚨 বিপদচিহ্ন: এগুলো দেখলে এখনই হাসপাতালে")
            st.markdown("""
- তীব্র পেটব্যথা
- বারবার বমি
- মাড়ি বা নাক থেকে রক্ত, কালো পায়খানা বা রক্তবমি
- অস্বাভাবিক দুর্বলতা, অস্থিরতা বা ঝিমুনি
- দ্রুত শ্বাস, হাত পা ঠান্ডা
- প্রস্রাব খুব কমে যাওয়া
""")
        with e2:
            st.subheader("💊 চিকিৎসার মূল কথা")
            st.markdown("""
- ডেঙ্গুর কোনো নির্দিষ্ট ভাইরাসবিরোধী ওষুধ নেই। চিকিৎসা মূলত সহায়ক: বিশ্রাম আর তরল।
- প্রচুর পানি, খাওয়ার স্যালাইন, ডাবের পানি, ফলের রস ও স্যুপ খেতে হবে।
- জ্বর কমাতে ডাক্তারের পরামর্শে প্যারাসিটামল ব্যবহার করা হয়।
- **অ্যাসপিরিন, আইবুপ্রোফেন, ডাইক্লোফেনাকের মতো ব্যথানাশক এড়িয়ে চলুন।** এতে রক্তক্ষরণের ঝুঁকি বাড়তে পারে।
- নিজে নিজে অ্যান্টিবায়োটিক বা স্টেরয়েড নয়।
- প্লেটলেট গোনা একটা সূচক মাত্র। ডাক্তারই ঠিক করবেন কখন ভর্তি দরকার।
- জ্বর থাকলে মশারির ভেতরে থাকুন, যাতে আপনার মাধ্যমে অন্যরা আক্রান্ত না হয়।
""")

    with d3:
        st.subheader("🏠 আপনার বাড়ির ঝুঁকি স্ক্যানার")
        st.write("আপনার বাড়ি বা আশপাশে কোন কোনটা আছে?")
        items = {
            "ফুলের টবের নিচের ট্রে": 2,
            "এসি বা ফ্রিজের পানির ট্রে": 2,
            "ঢাকনাহীন পানির ট্যাংক বা বালতি": 3,
            "পুরনো টায়ার": 3,
            "ডাবের খোসা বা ফেলে দেওয়া কৌটা": 2,
            "ছাদে জমা বৃষ্টির পানি": 3,
            "নির্মাণস্থলের জমা পানি": 3,
            "আটকে থাকা ড্রেন": 3,
        }
        picked = st.multiselect("যা আছে বেছে নিন", list(items), key="scan")
        risk = sum(items[i] for i in picked)
        st.progress(min(1.0, risk / sum(items.values())))
        if not picked:
            st.info("কিছু বেছে নিলে ঝুঁকির মাত্রা দেখা যাবে।")
        elif risk <= 5:
            st.success("কম ঝুঁকি। তবু সপ্তাহে একবার পরীক্ষা করুন।")
        elif risk <= 11:
            st.warning("মাঝারি ঝুঁকি। এই সপ্তাহেই পাত্রগুলো খালি করে ঘষে ধুয়ে ফেলুন।")
        else:
            st.error("উচ্চ ঝুঁকি! এখনই পদক্ষেপ নিন: পানি ফেলুন, ঢাকনা দিন, আর প্রতিবেশীদের জানান।")


# ───────────────────────── বাংলাদেশের ইতিহাস ও শেখার কেন্দ্র ─────────────────────────
with T_BD:
    st.header("🇧🇩 বাংলাদেশের ডেঙ্গু: যা ঘটেছিল, যা শিখেছি")
    st.caption("সংখ্যাগুলো সরকারি নজরদারিতে নথিভুক্ত হাসপাতাল-ভর্তি কেস (ডিজিএইচএস) থেকে প্রকাশিত গবেষণায় এসেছে। প্রকৃত সংখ্যা এর চেয়ে বেশি হতে পারে।")

    def num(n):
        return bn(f"{n:,}")

    O = {
        "২০০০": dict(y=2000, cases=5551, deaths=93),
        "২০১৯": dict(y=2019, cases=101354, deaths=164),
        "২০২৩": dict(y=2023, cases=321179, deaths=1705),
    }
    b1, b2, b3 = st.columns(3)
    for col, (yr, o), tag in zip((b1, b2, b3), O.items(), ("প্রথম বড় আউটব্রেক", "তখনকার সবচেয়ে বড়", "রেকর্ড")):
        col.markdown(
            f'<div class="kpi bad"><div class="l">{yr} · {tag}</div><div class="v">{num(o["cases"])}</div>'
            f'<div class="d bad">কেস · মৃত্যু {num(o["deaths"])}</div></div>', unsafe_allow_html=True)
    st.caption("২০১৯ সালের মৃত্যুর সংখ্যা সূত্রভেদে ১৬৪ থেকে ১৭৯ পর্যন্ত পাওয়া যায়। এখানে ১৬৪ দেখানো হয়েছে।")

    cc1, cc2 = st.columns([3, 2])
    with cc1:
        st.markdown("##### তিনটি আউটব্রেকের তুলনা: কেসের সংখ্যা")
        st.bar_chart(pd.Series({k: v["cases"] for k, v in O.items()}))
    with cc2:
        st.markdown("##### মৃত্যুহার (মৃত্যু ÷ কেস)")
        for k, v in O.items():
            cfr_pct = 100 * v["deaths"] / v["cases"]
            st.write(f"{k}: **{bn(format(cfr_pct, '.2f'))}%**")
        st.caption("কেস অনেক বেড়েছে, কিন্তু শতকরা মৃত্যুহার কমেছে। কারণ চিকিৎসা-ব্যবস্থাপনা আগের চেয়ে ভালো। তবু মোট মৃত্যু বেড়েছে, কারণ কেস বেড়েছে বহুগুণ।")

    st.subheader("সময়রেখা")
    st.markdown("""
<div class="tl">
<div class="ev"><div class="y">২০০০</div><div class="t">প্রথম বড় আউটব্রেক</div>
<div class="x">ঢাকায় প্রথম বড় আকারে ধরা পড়ে। প্রায় ৫,৫০০ কেস, ৯৩ জনের মৃত্যু। তখন রোগ চেনা আর ব্যবস্থাপনার অভিজ্ঞতা কম ছিল, তাই মৃত্যুহার ছিল বেশি।</div></div>
<div class="ev"><div class="y">২০১৯</div><div class="t">তখনকার সবচেয়ে বড় ঢেউ</div>
<div class="x">এক লাখের বেশি কেস। ঢাকার পাশাপাশি দেশের বাকি অংশেও প্রায় সমান কেস ধরা পড়ে। এই আউটব্রেক থেকে ঘনবসতির মহানগরে আগাম প্রস্তুতির শিক্ষা আসে।</div></div>
<div class="ev"><div class="y">২০২৩</div><div class="t">রেকর্ড ভাঙা বছর</div>
<div class="x">৩ লাখের বেশি কেস আর ১,৭০৫ জনের মৃত্যু। এক বছরে এত কেস আগে কখনো দেখা যায়নি। মাসিক কেস অক্টোবরে ৬৭,৭৬৯ থেকে নভেম্বরে ৩৫,২৬১ এ নামে। রোগটা ঢাকার বাইরেও ব্যাপকভাবে ছড়ায়।</div></div>
</div>
""", unsafe_allow_html=True)

    st.subheader("🎓 এই ঘটনাগুলো থেকে শিক্ষা, সিমুলেশনের সাথে মিলিয়ে")
    lessons = {
        "কেন দ্রুত প্রস্তুতি দরকার?": "বৃষ্টির পর কেস বাড়ে কয়েক সপ্তাহ দেরিতে। সিমুলেশনে বৃষ্টির আগেই লার্ভা অভিযান শুরু করলে ঢেউ ছোট থাকে, ঠিক বাস্তবের মতো।",
        "শুধু ঢাকা দেখলে কী হয়?": "২০১৯ ও ২০২৩ এ রোগ ঢাকার বাইরে ছড়িয়েছে। নজরদারি শুধু রাজধানীতে সীমিত রাখলে বাকি এলাকার ঢেউ ধরা পড়ে দেরিতে।",
        "হাসপাতাল ভরে গেলে?": "রেকর্ড কেসের বছরে হাসপাতালের ওপর চাপ সবচেয়ে বেশি পড়ে। সিমুলেশনে ধারণক্ষমতা পেরোলে মৃত্যুঝুঁকি তিন গুণ হয়, এটা সেই চাপেরই সরল রূপ।",
        "মৃত্যু কমানো যায় কীভাবে?": "মৃত্যুহার কমেছে সঠিক সময়ে রোগী চিনে সঠিক চিকিৎসা দিলে। তাই বিপদচিহ্ন জানা প্রত্যেকের জন্য জরুরি।",
    }
    pick = st.selectbox("একটা প্রশ্ন বেছে নিন", list(lessons), key="bd_lesson")
    st.info(lessons[pick])

    st.subheader("📚 শেখার কেন্দ্র")
    h1, h2 = st.columns(2)
    with h1:
        st.markdown("##### 🔤 পরিভাষা")
        gl = {
            "R (সংক্রমণ হার)": "একজন রোগী গড়ে কতজনকে সংক্রমিত করছে। ১ এর বেশি হলে আউটব্রেক বাড়ে।",
            "এপি কার্ভ": "সময়ের সাথে কেসের সংখ্যার লেখচিত্র। আউটব্রেকের আকার আর গতি দেখায়।",
            "মৃত্যুহার (CFR)": "মোট কেসের মধ্যে কতজন মারা গেছেন, শতকরা হারে।",
            "উৎস নিয়ন্ত্রণ": "মশার প্রজননস্থান শুরুতেই নষ্ট করা, যেমন জমা পানি ফেলে দেওয়া।",
            "নজরদারি": "নিয়মিত কেসের তথ্য সংগ্রহ করে আউটব্রেক আগেভাগে ধরা।",
            "কেস ডেফিনিশন": "কাকে রোগী ধরা হবে তার সুনির্দিষ্ট মানদণ্ড, যাতে সবাই একই হিসাব করে।",
        }
        term = st.selectbox("একটা শব্দ বেছে নিন", list(gl), key="gloss")
        st.success(gl[term])
    with h2:
        st.markdown("##### ⚖️ ভুল ধারণা বনাম সত্য")
        myths = {
            "ফগিং করলেই ডেঙ্গু শেষ": "ফগিং শুধু উড়ন্ত মশা মারে। লার্ভা থেকে যায়, তাই কয়েক দিনে আবার মশা আসে।",
            "ডেঙ্গু রোগী থেকে সরাসরি ছোঁয়ায় ছড়ায়": "না। মশা বাহক। রোগীকে মশারির ভেতরে রাখলে সংক্রমণ কমে।",
            "জ্বর কমে গেলে ভয় নেই": "অনেক সময় জ্বর কমার পরের দিনগুলোই সবচেয়ে ঝুঁকির। বিপদচিহ্ন খুঁজতে হয়।",
            "ডেঙ্গুতে যেকোনো ব্যথার ওষুধ চলে": "অ্যাসপিরিন, আইবুপ্রোফেনের মতো ওষুধ রক্তক্ষরণের ঝুঁকি বাড়াতে পারে। ডাক্তারের পরামর্শ ছাড়া নয়।",
        }
        m = st.selectbox("একটা ভুল ধারণা বেছে নিন", list(myths), key="myth")
        st.warning("সত্য: " + myths[m])

# ───────────────────────── ৪. আউটব্রেক তদন্ত ─────────────────────────
with T_CASE:
    st.header("🔬 আউটব্রেক তদন্ত: নিজে বিশ্লেষণ করুন")
    st.write("আপনি একজন স্বাস্থ্য কর্মকর্তা। চার সপ্তাহের ডেটা সামনে। হিসাব করে সিদ্ধান্ত নিন।")

    inv = pd.DataFrame({
        "ওয়ার্ড": ["মিরপুর", "মোহাম্মদপুর", "ধানমন্ডি", "বাড্ডা", "যাত্রাবাড়ী"],
        "জনসংখ্যা": [90000, 70000, 60000, 80000, 100000],
        "সপ্তাহ ১": [20, 15, 6, 25, 30],
        "সপ্তাহ ২": [28, 16, 9, 30, 33],
        "সপ্তাহ ৩": [40, 17, 14, 34, 36],
        "সপ্তাহ ৪": [58, 18, 22, 40, 39],
    }).set_index("ওয়ার্ড")
    inv["মোট কেস"] = inv[["সপ্তাহ ১", "সপ্তাহ ২", "সপ্তাহ ৩", "সপ্তাহ ৪"]].sum(axis=1)
    rain = pd.DataFrame({"বৃষ্টি (মিমি)": [20, 85, 140, 60]},
                        index=["সপ্তাহ ১", "সপ্তাহ ২", "সপ্তাহ ৩", "সপ্তাহ ৪"])

    k1, k2 = st.columns([3, 2])
    with k1:
        st.dataframe(inv, width="stretch")
    with k2:
        st.caption("সাপ্তাহিক বৃষ্টি (মিলিমিটার)")
        st.bar_chart(rain)

    st.subheader("ধাপ ১: হার বের করুন")
    st.write("আক্রান্তের হার প্রতি ১০,০০০ মানুষে = মোট কেস ÷ জনসংখ্যা × ১০,০০০।")
    sel = st.selectbox("একটা ওয়ার্ড বেছে নিন", list(inv.index), key="inv_sel")
    ans1 = st.number_input("আপনার হিসাব (দশমিক এক ঘর)", value=0.0, step=0.1, key="inv_a1")
    if st.button("যাচাই করুন", key="inv_b1"):
        right = inv.loc[sel, "মোট কেস"] / inv.loc[sel, "জনসংখ্যা"] * 10000
        if abs(ans1 - right) < 0.15:
            st.success(f"সঠিক! {sel} এর হার {bn(f'{right:.1f}')}।")
        else:
            st.error(f"হয়নি, আবার চেষ্টা করুন। সূত্র: {bn(int(inv.loc[sel, 'মোট কেস']))} ÷ {bn(int(inv.loc[sel, 'জনসংখ্যা']))} × ১০,০০০।")

    st.subheader("ধাপ ২: কোন ওয়ার্ডের হার সবচেয়ে বেশি?")
    rates = inv["মোট কেস"] / inv["জনসংখ্যা"] * 10000
    guess2 = st.radio("আপনার মত", list(inv.index), index=None, key="inv_g2")
    if guess2 and st.button("দেখুন", key="inv_b2"):
        top = rates.idxmax()
        second = rates.drop(top).idxmax()
        if guess2 == top:
            st.success(f"ঠিক। {top} এর হার {bn(f'{rates[top]:.1f}')}। কিন্তু {second} এর হার {bn(f'{rates[second]:.1f}')}, প্রায় সমান। এত কাছাকাছি হলে শুধু এই সংখ্যায় সিদ্ধান্ত নেওয়া কি নিরাপদ?")
        else:
            st.warning("কেসের সংখ্যা দেখে নয়, হার দেখে বেছেছেন কি? ধাপ ১ এর সূত্রে সবগুলো হিসাব করে মিলিয়ে দেখুন।")

    st.subheader("ধাপ ৩: কে সবচেয়ে দ্রুত বাড়ছে?")
    st.write("সপ্তাহ ৪ এর কেস ÷ সপ্তাহ ৩ এর কেস, মানে বৃদ্ধির গুণক। এটা ১ এর বেশি হলে বাড়ছে।")
    growth = inv["সপ্তাহ ৪"] / inv["সপ্তাহ ৩"]
    guess3 = st.radio("সবচেয়ে দ্রুত বাড়ছে কোন ওয়ার্ড?", list(inv.index), index=None, key="inv_g3")
    if guess3 and st.button("দেখুন", key="inv_b3"):
        fastest = growth.idxmax()
        if guess3 == fastest:
            st.success(f"ঠিক। {fastest} এর গুণক {bn(f'{growth[fastest]:.2f}')}।")
        else:
            st.warning("আবার হিসাব করুন।")
        st.info("এখন ভাবুন: যেটা সবচেয়ে দ্রুত বাড়ছে আর যেটার হার সবচেয়ে বেশি, একই ওয়ার্ড কি? সীমিত বাজেটে কাকে আগে দেবেন?")

    st.subheader("ধাপ ৪: বৃষ্টি কি কারণ?")
    st.write("ডেটায় সপ্তাহ ৩ এ বৃষ্টি সবচেয়ে বেশি, আর কেসও বেড়েই চলেছে।")
    guess4 = st.radio(
        "এই চার সপ্তাহের ডেটা দিয়ে কী বলা যায়?",
        ["প্রমাণিত, বৃষ্টিই কেস বাড়ায়",
         "ইঙ্গিত আছে, কিন্তু মাত্র চার সপ্তাহে প্রমাণ হয় না, মশার ডিম থেকে প্রাপ্তবয়স্ক হতে সময় লাগে",
         "বৃষ্টির সাথে কোনো সম্পর্ক নেই"],
        index=None, key="inv_g4")
    if guess4 and st.button("দেখুন", key="inv_b4"):
        if guess4.startswith("ইঙ্গিত"):
            st.success("সঠিক। বিলম্বিত প্রভাব আর অনেক সপ্তাহের ডেটা ছাড়া কারণ বলা যায় না। এটাই কনফাউন্ডিং থেকে সাবধান থাকার শিক্ষা।")
        else:
            st.error("খুব নিশ্চিত হয়ে গেছেন। ডেটা মাত্র চার সপ্তাহের, আর সময়ের ব্যবধানও বিবেচনা করতে হবে।")

    st.subheader("ধাপ ৫: আপনার সুপারিশ")
    st.text_area("কোন ওয়ার্ডে কী করবেন আর কেন? হিসাবের সংখ্যা উল্লেখ করুন।", height=140, key="inv_rec")
    st.write("নিজের লেখা মেলান:")
    checks = [
        st.checkbox("আমি হার ব্যবহার করেছি, শুধু কেসের সংখ্যা নয়", key="inv_c1"),
        st.checkbox("আমি বৃদ্ধির গতি বিবেচনা করেছি", key="inv_c2"),
        st.checkbox("আমি সীমিত বাজেটের কারণে অগ্রাধিকার ঠিক করেছি", key="inv_c3"),
        st.checkbox("আমি ডেটার সীমাবদ্ধতা উল্লেখ করেছি (অল্প সময়, রিপোর্টে দেরি)", key="inv_c4"),
        st.checkbox("আমি কী ঝুঁকি নিচ্ছি তা স্বীকার করেছি", key="inv_c5"),
    ]
    st.progress(sum(checks) / 5)
    st.metric("যুক্তির মান", f"{bn(sum(checks))} / ৫")
    if sum(checks) == 5:
        st.balloons()

# ───────────────────────── ৫. কুইজ ─────────────────────────
QUIZ = [
    ("ডেঙ্গুর মূল উৎস নিয়ন্ত্রণে সবচেয়ে কার্যকর কী?",
     ["ফগিং", "লার্ভা অভিযান", "কোনোটাই না"], 1,
     "ফগিং শুধু উড়ন্ত মশা মারে, লার্ভা থেকে যায়।"),
    ("ভারী বৃষ্টির পর কেস কেন বাড়ে?",
     ["মশার প্রজননস্থান বাড়ে", "মানুষ বেশি বের হয়", "ভাইরাস শক্তিশালী হয়"], 0,
     "জমা পানিতে এডিস মশা ডিম পাড়ে।"),
    ("হাসপাতাল ভরে গেলে কী হয়?",
     ["কিছু না", "মৃত্যুঝুঁকি বাড়ে", "কেস কমে যায়"], 1,
     "চিকিৎসার সুযোগ কমে, তাই মৃত্যুর হার বাড়ে।"),
    ("R এর মান ১ এর বেশি হলে কী বোঝায়?",
     ["আউটব্রেক কমছে", "আউটব্রেক বাড়ছে", "স্থির আছে"], 1,
     "একজন গড়ে একজনের বেশি মানুষকে সংক্রমিত করছে।"),
    ("এডিস মশা সাধারণত কখন কামড়ায়?",
     ["শুধু রাতে", "দিনে, ভোরে ও বিকেলে", "শুধু শীতে"], 1,
     "এডিস মশা দিনের বেলায় সক্রিয়।"),
    ("আউটব্রেক তদন্তের প্রথম ধাপগুলোর একটি কোনটি?",
     ["কেস ডেফিনিশন ঠিক করা", "টিকা বিতরণ", "পুরস্কার দেওয়া"], 0,
     "কাকে কেস ধরব, আগে সেটা ঠিক করতে হয়।"),
    ("এপি কার্ভ কী দেখায়?",
     ["সময় ধরে কেসের সংখ্যা", "মশার প্রজাতি", "বাজেট"], 0,
     "এটি সময়ের সাথে কেসের বিস্তার দেখায়।"),
    ("সীমিত বাজেটে কোনটা সবচেয়ে বুদ্ধিমানের সিদ্ধান্ত?",
     ["সবকিছু একসাথে সব জায়গায়", "সবচেয়ে বেশি কেসের এলাকায় আগে", "কিছুই না করা"], 1,
     "ঝুঁকি বেশি যেখানে, সম্পদ আগে সেখানে।"),
]

with T_QUIZ:
    st.header("📝 শেখার পরীক্ষা")
    if g["week"] <= WEEKS:
        st.info("কুইজ খুলবে বারো সপ্তাহের সিমুলেশন শেষ হলে। আগে খেলাটা শেষ করুন, তারপর এখানে ফিরে আসুন।")
    else:
        answers = [st.radio(f"{bn(i + 1)}. {q}", opts, index=None, key=f"quiz{i}")
                   for i, (q, opts, ans, why) in enumerate(QUIZ)]
        if st.button("উত্তর জমা দিন"):
            right = 0
            for (q, opts, ans, why), a in zip(QUIZ, answers):
                if a == opts[ans]:
                    right += 1
                else:
                    st.error(f"❌ {q}")
                    st.caption(f"সঠিক উত্তর: {opts[ans]}। {why}")
            st.metric("আপনার স্কোর", f"{bn(right)} / {bn(len(QUIZ))}")
            if right == len(QUIZ):
                st.balloons()
                st.success("🏆 নিখুঁত! পুরো বিষয়টা আপনি বুঝেছেন।")
            elif right >= 5:
                st.info("ভালো করেছেন। ভুলগুলো দেখে আবার খেলুন।")
            else:
                st.warning("আরেকবার খেলে ব্যাখ্যাগুলো পড়ুন।")

# ───────────────────────── ৬. পদ্ধতি ─────────────────────────
with T_ABOUT:
    st.header("📘 মডেল ও পদ্ধতি")
    ab1, ab2 = st.columns(2)
    with ab1:
        st.markdown("""<div class="card"><h4>মডেল কীভাবে কাজ করে</h4>

- প্রতি সপ্তাহে কেস গুণ হয় একটি কার্যকর হার (R) দিয়ে। ভারী বৃষ্টিতে R বাড়ে।
- লার্ভা অভিযান R সবচেয়ে বেশি কমায় এবং কয়েক সপ্তাহ টিকে থাকে।
- সচেতনতা ধীরে কাজ করে, ফগিং শুধু ওই সপ্তাহে সামান্য কমায়।
- এক ওয়ার্ডের কেস পাশের ওয়ার্ডে ছড়ায়।
- সাপ্তাহিক কেস হাসপাতালের ধারণক্ষমতা ছাড়ালে মৃত্যুর হার বাড়ে।
</div>""", unsafe_allow_html=True)
    with ab2:
        st.markdown("""<div class="card"><h4>শিক্ষকদের জন্য</h4>

- বাঁ পাশের শিক্ষক প্যানেলে বাজেট, R আর হাসপাতালের ধারণক্ষমতা বদলানো যায়।
- নিজের এলাকার ডেটা সিএসভি আকারে আপলোড করা যায়। নমুনা ফাইল প্যানেলেই আছে।
- সেটিং বদলালে «নতুন করে শুরু» চাপতে হবে।
- শিক্ষার্থীরা শেষে ফলাফল সিএসভি নামিয়ে জমা দিতে পারে।
</div>""", unsafe_allow_html=True)

    st.subheader("📋 এপিডেমিওলজির ধাপ: সিমুলেশনে আপনি যা করছেন")
    st.markdown("""
1. **নজরদারি:** কেসের সংখ্যা দেখা।
2. **বিশ্লেষণ:** কোন ওয়ার্ডে কত দ্রুত বাড়ছে, তা তুলনা করা।
3. **সিদ্ধান্ত:** সীমিত সম্পদ কোথায় দেবেন, ঠিক করা।
4. **মূল্যায়ন:** কিছু না করলে কী হতো, তার সাথে তুলনা।
""")
    st.warning("এটি শেখানোর জন্য সরলীকৃত মডেল। সংখ্যাগুলো বাস্তব পূর্বাভাস নয়, আর খরচের অঙ্কও কাল্পনিক।")

    if g["week"] > WEEKS and g["log"]:
        st.subheader("🧭 আপনার কৌশলের পর্যালোচনা")
        n_larva = sum(e["সিদ্ধান্ত"].count("লার্ভা অভিযান") for e in g["log"])
        n_fog = sum(e["সিদ্ধান্ত"].count("ফগিং") for e in g["log"])
        n_aw = sum(e["সিদ্ধান্ত"].count("সচেতনতা প্রচার") for e in g["log"])
        first_larva = next((e["সপ্তাহ"] for e in g["log"] if "লার্ভা অভিযান" in e["সিদ্ধান্ত"]), None)
        full_weeks = sum(1 for e in g["log"] if e["হাসপাতাল ভরা"])
        notes = []
        if first_larva is None:
            notes.append("একবারও লার্ভা অভিযান চালাননি। এটাই R কমানোর সবচেয়ে শক্তিশালী উপায় ছিল।")
        elif first_larva > 3:
            notes.append(f"লার্ভা অভিযান শুরু করেছেন সপ্তাহ {bn(first_larva)} এ। আরও আগে শুরু করলে কেসের ঢেউ ছোট থাকত।")
        if n_fog > n_larva:
            notes.append("ফগিংয়ে বেশি খরচ করেছেন। এর প্রভাব ওই এক সপ্তাহেই ফুরিয়ে যায়।")
        if n_aw == 0:
            notes.append("সচেতনতা প্রচার একবারও দেননি। খরচ কম, আর প্রভাব ধীরে জমে ওঠে।")
        if full_weeks:
            notes.append(f"{bn(full_weeks)} সপ্তাহ হাসপাতাল ভরে ছিল। বৃষ্টির আগেই প্রস্তুতি নিলে এটা এড়ানো যেত।")
        if not notes:
            notes.append("কৌশলটা সুসংগত ছিল। উৎস নিয়ন্ত্রণ আগে, হাসপাতাল সামলে, খরচও মেপে।")
        for n in notes:
            st.markdown(f"- {n}")

st.markdown('<div class="footer">তৈরি করেছেন জাহিদুল, নর্থ সাউথ ইউনিভার্সিটি · শিক্ষামূলক সিমুলেশন, বাস্তব পূর্বাভাস নয়</div>',
            unsafe_allow_html=True)
