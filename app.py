import streamlit as st
import pandas as pd

st.set_page_config(page_title="ডেঙ্গু আউটব্রেক সিমুলেটর", page_icon="🦟", layout="wide")
st.markdown("""
<style>
.navbar{position:sticky;top:0;z-index:99;display:flex;flex-wrap:wrap;gap:8px;padding:10px 14px;margin:8px 0 18px 0;background:rgba(255,255,255,.85);backdrop-filter:blur(10px);border-radius:14px;box-shadow:0 4px 16px rgba(30,64,175,.12);}
.navbar a{text-decoration:none;color:#1e3a8a;font-weight:600;padding:6px 14px;border-radius:999px;background:#eef2ff;transition:.2s;}
.navbar a:hover{background:linear-gradient(90deg,#2563eb,#14b8a6);color:#fff;transform:translateY(-2px);}
</style>
<div class="navbar">
<a href="#sec-game">🎮 সিমুলেশন</a>
<a href="#sec-map">🗺️ ম্যাপ</a>
<a href="#sec-learn">🦠 ডেঙ্গু জানো</a>
<a href="#sec-case">🔬 তদন্ত</a>
<a href="#sec-quiz">📝 কুইজ</a>
</div>
<div id="sec-game"></div>
""", unsafe_allow_html=True)
WEEKS = 12
COST = {"ফগিং": 20, "লার্ভা অভিযান": 35, "সচেতনতা প্রচার": 10}
DEFAULT = pd.DataFrame({
    "ward": ["মিরপুর", "মোহাম্মদপুর", "ধানমন্ডি", "বাড্ডা", "যাত্রাবাড়ী"],
    "cases": [12, 9, 6, 15, 18],
    "population": [90000, 70000, 60000, 80000, 100000],
})

with st.sidebar:
    st.header("⚙️ শিক্ষক প্যানেল")
    budget0 = st.slider("সাপ্তাহিক বাজেট", 30, 150, 80, 5)
    r0 = st.slider("সংক্রমণের হার (R)", 1.1, 1.8, 1.4, 0.05)
    rain0 = st.checkbox("৫ থেকে ৭ সপ্তাহে ভারী বৃষ্টি", True)
    cap0 = st.slider("হাসপাতালের সাপ্তাহিক ধারণক্ষমতা", 100, 1000, 400, 50)
    up = st.file_uploader("নিজের এলাকার ডেটা (সিএসভি: ward, cases, population)", type="csv")
    restart = st.button("🔄 নতুন করে শুরু")
    st.caption("সেটিং বদলালে নতুন করে শুরু চাপুন।")

df = DEFAULT
if up is not None:
    try:
        tmp = pd.read_csv(up)
        if {"ward", "cases", "population"} <= set(tmp.columns):
            df = tmp
        else:
            st.sidebar.error("কলামের নাম ward, cases, population হতে হবে।")
    except Exception:
        st.sidebar.error("ফাইলটি পড়া গেল না।")

def init():
    st.session_state.g = dict(
        week=1,
        cases={w: float(c) for w, c in zip(df.ward, df.cases)},
        larvae={w: 0.0 for w in df.ward},
        aware={w: 0.0 for w in df.ward},
        hist=[], log=[], deaths=0.0, spent=0,
        p=dict(budget=budget0, r=r0, rain=rain0, cap=cap0),
    )

if "g" not in st.session_state or restart:
    init()
g = st.session_state.g
p = g["p"]

def bump(wk):
    return 0.2 if (p["rain"] and 5 <= wk <= 7) else 0.0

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
    g["log"].append({"সপ্তাহ": wk, "মোট কেস": round(tot), "খরচ": cost,
                     "হাসপাতাল ভরা": tot > p["cap"],
                     "সিদ্ধান্ত": "; ".join(f"{w}: {', '.join(a) or 'কিছু না'}" for w, a in plan.items())})
    g["cases"] = new
    g["week"] += 1

st.title("🦟 ঢাকার ডেঙ্গু আউটব্রেক সিমুলেটর")
st.caption("তৈরি করেছেন: জাহিদুল দিহাজ, নর্থ সাউথ ইউনিভার্সিটি | সব ডেটা শেখার জন্য বানানো, আসল রিপোর্ট নয়।")

t1, t2, t3 = st.tabs(["🎮 সিমুলেশন", "📊 বিশ্লেষণ", "📘 পদ্ধতি"])

with t1:
    if g["week"] <= WEEKS:
        wk = g["week"]
        tot = sum(g["cases"].values())
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("সপ্তাহ", f"{wk} / {WEEKS}")
        c2.metric("এই সপ্তাহের মোট কেস", int(tot))
        c3.metric("হাসপাতালের ব্যবহার", f"{int(100 * tot / p['cap'])}%")
        c4.metric("আনুমানিক মৃত্যু", int(g["deaths"]))
        if bump(wk) > 0:
            st.warning("🌧️ ভারী বৃষ্টি চলছে, মশা বাড়ছে।")
        if tot > p["cap"]:
            st.error("🏥 হাসপাতাল ভরে গেছে, মৃত্যুর ঝুঁকি তিন গুণ।")
        st.subheader(f"সপ্তাহ {wk}: প্রতি ওয়ার্ডে ব্যবস্থা বেছে নাও")
        st.write(f"সাপ্তাহিক বাজেট {p['budget']}। খরচ: ফগিং ২০, লার্ভা অভিযান ৩৫, সচেতনতা ১০।")
        cols = st.columns(len(df))
        plan = {}
        for col, (w, pop) in zip(cols, zip(df.ward, df.population)):
            with col:
                st.markdown(f"**{w}**")
                st.write(f"কেস: {int(g['cases'][w])}")
                st.caption(f"১০ হাজারে {10000 * g['cases'][w] / pop:.1f}")
                plan[w] = st.multiselect("ব্যবস্থা", list(COST), key=f"{w}_{wk}")
        cost = sum(COST[a] for acts in plan.values() for a in acts)
        st.info(f"মোট খরচ: {cost} / {p['budget']}")
        if st.button("✅ সপ্তাহ শেষ করো"):
            if cost > p["budget"]:
                st.error("বাজেটের বেশি খরচ হয়ে যাচ্ছে।")
            else:
                step(plan, cost)
                st.rerun()
        if g["hist"]:
            st.line_chart(pd.DataFrame(g["hist"]).set_index("সপ্তাহ"))
    else:
        mine = [sum(v for k, v in h.items() if k != "সপ্তাহ") for h in g["hist"]]
        base = baseline()
        averted = sum(base) - sum(mine)
        ratio = averted / sum(base)
        grade = "A" if ratio > 0.6 else "B" if ratio > 0.4 else "C" if ratio > 0.2 else "D"
        st.success("🏁 ১২ সপ্তাহ শেষ! তোমার রিপোর্ট")
        a, b, c, d = st.columns(4)
        a.metric("মোট কেস", int(sum(mine)))
        b.metric("আটকানো কেস", int(averted))
        c.metric("আনুমানিক মৃত্যু", int(g["deaths"]))
        d.metric("গ্রেড", grade)
        st.write(f"মোট খরচ {g['spent']}। প্রতি ১০০ খরচে আটকানো কেস প্রায় {100 * averted / max(g['spent'], 1):.0f}।")
        st.line_chart(pd.DataFrame({"তোমার সিদ্ধান্তে": mine, "কিছু না করলে": base}, index=range(1, WEEKS + 1)))
        logdf = pd.DataFrame(g["log"])
        st.dataframe(logdf, use_container_width=True)
        st.download_button("⬇️ ফলাফল ডাউনলোড", logdf.to_csv(index=False).encode("utf-8-sig"), "result.csv")

with t2:
    if g["hist"]:
        h = pd.DataFrame(g["hist"]).set_index("সপ্তাহ")
        st.write("ওয়ার্ড ধরে সাপ্তাহিক কেস")
        st.area_chart(h)
        st.write("বর্তমান কেস, ওয়ার্ড অনুযায়ী")
        st.bar_chart(pd.Series({w: round(c) for w, c in g["cases"].items()}))
        st.dataframe(h, use_container_width=True)
    else:
        st.info("আগে সিমুলেশনে অন্তত এক সপ্তাহ খেলো।")

with t3:
    st.markdown("""
**মডেল কীভাবে কাজ করে**
- প্রতি সপ্তাহে কেস গুণ হয় একটি কার্যকর হার (R) দিয়ে। ভারী বৃষ্টিতে R বাড়ে।
- লার্ভা অভিযান R সবচেয়ে বেশি কমায় এবং কয়েক সপ্তাহ টিকে থাকে।
- সচেতনতা ধীরে কাজ করে, ফগিং শুধু ওই সপ্তাহে সামান্য কমায়।
- এক ওয়ার্ডের কেস পাশের ওয়ার্ডে ছড়ায়।
- সাপ্তাহিক কেস হাসপাতালের ধারণক্ষমতা ছাড়ালে মৃত্যুর হার বাড়ে।

**শিক্ষকদের জন্য:** সাইডবারে বাজেট, R, ধারণক্ষমতা বদলানো যায়, আর নিজের এলাকার সিএসভি আপলোড করা যায়।
""")

st.divider()
st.markdown('<div id="sec-map"></div>', unsafe_allow_html=True)
st.header("🗺️ ঢাকার ম্যাপ ও অর্জন")

coords = {
    "মিরপুর": (23.8223, 90.3654),
    "মোহাম্মদপুর": (23.7662, 90.3589),
    "ধানমন্ডি": (23.7461, 90.3742),
    "বাড্ডা": (23.7806, 90.4265),
    "যাত্রাবাড়ী": (23.7104, 90.4344),
}
rows = [
    {"lat": coords[w][0], "lon": coords[w][1], "size": max(c, 1) * 8}
    for w, c in g["cases"].items() if w in coords
]
if rows:
    st.map(pd.DataFrame(rows), size="size")

load = sum(g["cases"].values()) / p["cap"]
st.write("🏥 হাসপাতালের ভরার মাত্রা")
st.progress(min(1.0, load))

if g["week"] > WEEKS:
    st.subheader("🏅 তোমার অর্জন")
    larva_count = sum(e["সিদ্ধান্ত"].count("লার্ভা অভিযান") for e in g["log"])
    never_full = not any(e["হাসপাতাল ভরা"] for e in g["log"])
    saver = g["spent"] < 0.7 * p["budget"] * WEEKS
    if larva_count >= 10:
        st.success("🛡️ লার্ভা যোদ্ধা: তুমি উৎসেই মশা থামিয়েছ।")
    if never_full:
        st.success("🏥 হাসপাতাল রক্ষক: একবারও হাসপাতাল ভরেনি।")
    if saver:
        st.success("💰 মিতব্যয়ী: বাজেটের ৩০ শতাংশ বাঁচিয়েছ।")
    if larva_count < 10 and not never_full and not saver:
        st.info("এবার কোনো ব্যাজ মেলেনি। আবার খেলে দেখো, লার্ভা অভিযান আগেভাগে দিলে ফল ভালো।")
st.sidebar.image("logo.png", use_container_width=True)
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

if g["week"] > WEEKS:
    st.divider()
    st.markdown('<div id="sec-quiz"></div>', unsafe_allow_html=True)
    st.header("📝 শেখার পরীক্ষা")
    answers = []
    for i, (q, opts, ans, why) in enumerate(QUIZ):
        answers.append(st.radio(f"{i + 1}. {q}", opts, index=None, key=f"quiz{i}"))
    if st.button("উত্তর জমা দাও"):
        right = 0
        for (q, opts, ans, why), a in zip(QUIZ, answers):
            if a == opts[ans]:
                right += 1
            else:
                st.error(f"❌ {q}")
                st.caption(f"সঠিক উত্তর: {opts[ans]}। {why}")
        st.metric("তোমার স্কোর", f"{right} / {len(QUIZ)}")
        if right == len(QUIZ):
            st.balloons()
            st.success("🏆 নিখুঁত! তুমি পুরো বিষয়টা বুঝেছ।")
        elif right >= 5:
            st.info("ভালো করেছ। ভুলগুলো দেখে আবার খেলো।")
        else:
            st.warning("আরেকবার খেলে ব্যাখ্যাগুলো পড়ো।")
st.markdown("""
<style>
@keyframes aurora{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes rainmove{to{background-position:-40px 90px}}
@keyframes slide{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@keyframes drive{from{left:-12%}to{left:112%}}
@keyframes fly{0%{left:-5%;top:22%;transform:rotate(0deg)}25%{top:38%}50%{top:16%;transform:rotate(18deg)}75%{top:42%}100%{left:105%;top:26%;transform:rotate(0deg)}}
@keyframes scroll{to{transform:translateX(-100%)}}

.stApp{background:linear-gradient(120deg,#e0e7ff,#fce7f3,#cffafe,#fef9c3);background-size:400% 400%;animation:aurora 18s ease infinite;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#ede9fe,#cffafe);}
.block-container{padding-bottom:120px;}
h1{background:linear-gradient(90deg,#7c3aed,#06b6d4,#f59e0b,#ec4899,#7c3aed);background-size:300% 100%;-webkit-background-clip:text;-webkit-text-fill-color:transparent;animation:aurora 6s linear infinite;font-weight:900;}
h2,h3{color:#4c1d95;}
[data-testid="stMetric"]{background:rgba(255,255,255,.72);backdrop-filter:blur(8px);border-radius:16px;padding:14px;border-top:5px solid #7c3aed;box-shadow:0 8px 24px rgba(124,58,237,.18);transition:.3s;}
[data-testid="stMetric"]:hover{transform:translateY(-6px);box-shadow:0 14px 30px rgba(236,72,153,.3);}
.stButton>button{background:linear-gradient(90deg,#7c3aed,#ec4899);color:#fff;border:none;border-radius:12px;font-weight:700;padding:.5rem 1.2rem;transition:.25s;}
.stButton>button:hover{transform:scale(1.06);box-shadow:0 8px 20px rgba(236,72,153,.4);color:#fff;}

.rain{position:fixed;inset:0;pointer-events:none;z-index:1;background:repeating-linear-gradient(100deg,transparent 0 18px,rgba(59,130,246,.16) 18px 19px);background-size:40px 90px;animation:rainmove .7s linear infinite;}
.sky{position:fixed;bottom:34px;left:0;width:100%;font-size:48px;opacity:.35;white-space:nowrap;overflow:hidden;pointer-events:none;z-index:0;}
.sky span{display:inline-block;letter-spacing:14px;animation:slide 45s linear infinite;}
.veh{position:fixed;font-size:42px;pointer-events:none;z-index:999;animation:drive linear infinite;}
.m{position:fixed;font-size:28px;pointer-events:none;z-index:999;animation:fly linear infinite;}
.tick{position:fixed;bottom:0;left:0;width:100%;background:linear-gradient(90deg,#312e81,#6d28d9);color:#fde68a;padding:7px 0;z-index:1000;overflow:hidden;white-space:nowrap;font-weight:600;}
.tick span{display:inline-block;padding-left:100%;animation:scroll 38s linear infinite;}
</style>

<div class="rain"></div>
<div class="sky"><span>🏢🏬🕌🏗️🏙️🏢🏭🏬🕌🏗️🏙️🏢🏢🏬🕌🏗️🏙️🏢🏭🏬🕌🏗️🏙️🏢</span></div>
<div class="veh" style="bottom:46px;animation-duration:17s;">🛺</div>
<div class="veh" style="bottom:58px;animation-duration:12s;animation-delay:-6s;">🚌</div>
<div class="veh" style="bottom:44px;animation-duration:22s;animation-delay:-11s;">🚲</div>
<div class="m" style="animation-duration:13s;">🦟</div>
<div class="m" style="animation-duration:19s;animation-delay:-7s;">🦟</div>
<div class="m" style="animation-duration:16s;animation-delay:-12s;">🦟</div>
<div class="tick"><span>⚠️ খোলা ড্রেন, ডাবের খোসা, পুরনো টায়ার, ছাদের টব আর নির্মাণস্থলের জমা পানিতে এডিস মশা ডিম পাড়ে &nbsp;•&nbsp; 💧 সপ্তাহে একবার জমা পানি ফেলুন &nbsp;•&nbsp; 🧴 দিনে ও ভোরে মশারি আর রিপেল্যান্ট ব্যবহার করুন &nbsp;•&nbsp; 🏥 জ্বর তিন দিন থাকলে ডাক্তার দেখান</span></div>
""", unsafe_allow_html=True)
st.markdown("""
<style>
.stApp{background:#f8fafc;}
[data-testid="stSidebar"]{background:#eef2ff;}
h1{color:#1e3a8a;font-weight:800;}
h2,h3{color:#1e40af;}
[data-testid="stMetric"]{background:#fff;border-radius:12px;padding:14px;border-left:5px solid #2563eb;box-shadow:0 2px 10px rgba(15,23,42,.08);}
.stButton>button{background:#2563eb;color:#fff;border:none;border-radius:8px;font-weight:600;}
.stButton>button:hover{background:#1d4ed8;color:#fff;}
</style>
""", unsafe_allow_html=True)

st.divider()
st.header("🏙️ ঢাকার প্রেক্ষাপট: কেন বাড়ে ডেঙ্গু?")
a, b = st.columns(2)
with a:
    st.subheader("ঝুঁকির কারণ")
    st.markdown("""
- **ঘনবসতি:** অল্প জায়গায় বেশি মানুষ, তাই সংক্রমণ দ্রুত ছড়ায়।
- **খোলা ও আটকে যাওয়া ড্রেন:** বর্ষায় পানি জমে থাকে।
- **নির্মাণস্থল:** খোলা জায়গায় পানি জমে, মশা ডিম পাড়ে।
- **ছাদ ও বারান্দার টব, পুরনো টায়ার, ডাবের খোসা:** ছোট পাত্রেও এডিস প্রজনন করে।
- **বৃষ্টির পরের সপ্তাহগুলো:** কেস বাড়ার সবচেয়ে ঝুঁকিপূর্ণ সময়।
""")
with b:
    st.subheader("কার কী দায়িত্ব")
    st.markdown("""
- **সিটি করপোরেশন:** ড্রেন পরিষ্কার, লার্ভা জরিপ, ফগিং।
- **স্বাস্থ্য বিভাগ:** কেস নজরদারি, হাসপাতাল প্রস্তুতি।
- **বাড়ির মালিক ও নির্মাণ প্রতিষ্ঠান:** নিজের চত্বরে জমা পানি সরানো।
- **সাধারণ মানুষ:** সপ্তাহে একবার পাত্র খালি করা, জ্বর হলে দ্রুত ডাক্তার।
""")

with st.expander("📋 এপিডেমিওলজির ধাপ: সিমুলেশনে তুমি যা করছ"):
    st.markdown("""
1. **নজরদারি:** কেসের সংখ্যা দেখা।
2. **বিশ্লেষণ:** কোন ওয়ার্ডে কত দ্রুত বাড়ছে, তা তুলনা করা।
3. **সিদ্ধান্ত:** সীমিত সম্পদ কোথায় দেবে, ঠিক করা।
4. **মূল্যায়ন:** কিছু না করলে কী হতো, তার সাথে তুলনা।
""")
st.markdown("""
<style>
.rain,.sky,.veh,.m,.tick{display:none !important;}
.stApp{animation:none !important;background:#f8fafc !important;}
h1{animation:none !important;background:none !important;-webkit-text-fill-color:#1e3a8a !important;color:#1e3a8a !important;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
@keyframes fadeUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes bob{0%,100%{transform:translateY(0) rotate(-6deg)}50%{transform:translateY(-16px) rotate(6deg)}}
@keyframes sheen{0%{background-position:0% 50%}100%{background-position:200% 50%}}

.stApp{background:radial-gradient(1200px 600px at 10% -10%,#e0e7ff 0,transparent 60%),radial-gradient(900px 500px at 100% 0,#ccfbf1 0,transparent 55%),#f8fafc !important;animation:none !important;}
.block-container{animation:fadeUp .7s ease both;}

h1{background:linear-gradient(90deg,#1e3a8a,#0ea5e9,#14b8a6,#1e3a8a) !important;background-size:200% auto !important;-webkit-background-clip:text !important;-webkit-text-fill-color:transparent !important;animation:sheen 8s linear infinite !important;font-weight:800 !important;}

[data-testid="stMetric"]{background:rgba(255,255,255,.75) !important;backdrop-filter:blur(10px);border:1px solid rgba(148,163,184,.25);border-left:5px solid #0ea5e9 !important;border-radius:16px !important;box-shadow:0 6px 24px rgba(30,64,175,.10) !important;transition:transform .3s,box-shadow .3s;}
[data-testid="stMetric"]:hover{transform:translateY(-5px);box-shadow:0 14px 30px rgba(14,165,233,.22) !important;}

.stButton>button{background:linear-gradient(90deg,#2563eb,#14b8a6) !important;color:#fff !important;border:none !important;border-radius:12px !important;font-weight:700 !important;transition:transform .2s,box-shadow .2s;}
.stButton>button:hover{transform:translateY(-2px) scale(1.03);box-shadow:0 10px 22px rgba(20,184,166,.35);}

button[data-baseweb="tab"]{font-weight:600;font-size:1.02rem;}
button[data-baseweb="tab"][aria-selected="true"]{color:#1d4ed8;}
.stProgress>div>div>div>div{background:linear-gradient(90deg,#14b8a6,#2563eb) !important;}

.mz{position:fixed;pointer-events:none;z-index:999;opacity:.85;animation:bob 4.5s ease-in-out infinite;}
</style>
<div class="mz" style="right:28px;bottom:28px;font-size:34px;">🦟</div>
<div class="mz" style="left:26px;top:96px;font-size:24px;animation-duration:6s;animation-delay:-2s;">🦟</div>
""", unsafe_allow_html=True)
st.divider()
st.header("🔬 আউটব্রেক তদন্ত: নিজে বিশ্লেষণ করো")
st.write("তুমি একজন স্বাস্থ্য কর্মকর্তা। চার সপ্তাহের ডেটা তোমার সামনে। হিসাব করে সিদ্ধান্ত নাও।")

inv = pd.DataFrame({
    "ওয়ার্ড": ["মিরপুর", "মোহাম্মদপুর", "ধানমন্ডি", "বাড্ডা", "যাত্রাবাড়ী"],
    "জনসংখ্যা": [90000, 70000, 60000, 80000, 100000],
    "সপ্তাহ ১": [20, 15, 6, 25, 30],
    "সপ্তাহ ২": [28, 16, 9, 30, 33],
    "সপ্তাহ ৩": [40, 17, 14, 34, 36],
    "সপ্তাহ ৪": [58, 18, 22, 40, 39],
}).set_index("ওয়ার্ড")
inv["মোট কেস"] = inv[["সপ্তাহ ১", "সপ্তাহ ২", "সপ্তাহ ৩", "সপ্তাহ ৪"]].sum(axis=1)
rain = pd.DataFrame({"বৃষ্টি (মিমি)": [20, 85, 140, 60]}, index=["সপ্তাহ ১", "সপ্তাহ ২", "সপ্তাহ ৩", "সপ্তাহ ৪"])

c1, c2 = st.columns([3, 2])
with c1:
    st.dataframe(inv, use_container_width=True)
with c2:
    st.bar_chart(rain)

st.subheader("ধাপ ১: হার বের করো")
st.write("আক্রান্তের হার প্রতি ১০,০০০ মানুষে = মোট কেস ÷ জনসংখ্যা × ১০,০০০।")
sel = st.selectbox("একটা ওয়ার্ড বেছে নাও", list(inv.index), key="inv_sel")
ans1 = st.number_input("তোমার হিসাব (দশমিক এক ঘর)", value=0.0, step=0.1, key="inv_a1")
if st.button("যাচাই করো", key="inv_b1"):
    right = inv.loc[sel, "মোট কেস"] / inv.loc[sel, "জনসংখ্যা"] * 10000
    if abs(ans1 - right) < 0.15:
        st.success(f"সঠিক! {sel} এর হার {right:.1f}।")
    else:
        st.error(f"হয়নি। আবার চেষ্টা করো। সূত্র: {int(inv.loc[sel, 'মোট কেস'])} ÷ {int(inv.loc[sel, 'জনসংখ্যা'])} × ১০,০০০।")

st.subheader("ধাপ ২: কোন ওয়ার্ডের হার সবচেয়ে বেশি?")
rates = inv["মোট কেস"] / inv["জনসংখ্যা"] * 10000
guess2 = st.radio("তোমার মত", list(inv.index), index=None, key="inv_g2")
if guess2 and st.button("দেখো", key="inv_b2"):
    top = rates.idxmax()
    if guess2 == top:
        st.success(f"ঠিক। {top} এর হার {rates[top]:.1f}। কিন্তু দেখো, বাড্ডার হার {rates['বাড্ডা']:.1f}, প্রায় সমান! এত কাছাকাছি হলে শুধু এই সংখ্যায় সিদ্ধান্ত নেওয়া কি নিরাপদ?")
    else:
        st.warning("কেসের সংখ্যা দেখে নয়, হার দেখে বেছেছ কি? ধাপ ১ এর সূত্রে সবগুলো হিসাব করে মিলিয়ে দেখো।")

st.subheader("ধাপ ৩: কে সবচেয়ে দ্রুত বাড়ছে?")
st.write("সপ্তাহ ৪ এর কেস ÷ সপ্তাহ ৩ এর কেস, মানে বৃদ্ধির গুণক। এটা ১ এর বেশি হলে বাড়ছে।")
growth = inv["সপ্তাহ ৪"] / inv["সপ্তাহ ৩"]
guess3 = st.radio("সবচেয়ে দ্রুত বাড়ছে কে?", list(inv.index), index=None, key="inv_g3")
if guess3 and st.button("দেখো", key="inv_b3"):
    fastest = growth.idxmax()
    if guess3 == fastest:
        st.success(f"ঠিক। {fastest} এর গুণক {growth[fastest]:.2f}।")
    else:
        st.warning("আবার হিসাব করো।")
    st.write("এখন ভাবো: যেটা সবচেয়ে দ্রুত বাড়ছে আর যেটার হার সবচেয়ে বেশি, একই ওয়ার্ড কি? সীমিত বাজেটে কাকে আগে দেবে?")

st.subheader("ধাপ ৪: বৃষ্টি কি কারণ?")
st.write("ডেটায় সপ্তাহ ৩ এ বৃষ্টি সবচেয়ে বেশি, আর কেসও বেড়েই চলেছে।")
guess4 = st.radio(
    "এই চার সপ্তাহের ডেটা দিয়ে কী বলা যায়?",
    ["প্রমাণিত, বৃষ্টিই কেস বাড়ায়",
     "ইঙ্গিত আছে, কিন্তু মাত্র চার সপ্তাহে প্রমাণ হয় না, মশার ডিম থেকে প্রাপ্তবয়স্ক হতে সময় লাগে",
     "বৃষ্টির সাথে কোনো সম্পর্ক নেই"],
    index=None, key="inv_g4")
if guess4 and st.button("দেখো", key="inv_b4"):
    if guess4.startswith("ইঙ্গিত"):
        st.success("সঠিক। বিলম্বিত প্রভাব আর অনেক সপ্তাহের ডেটা ছাড়া কারণ বলা যায় না। এটাই কনফাউন্ডিং থেকে সাবধান থাকার শিক্ষা।")
    else:
        st.error("খুব নিশ্চিত হয়ে গেছ। ডেটা মাত্র চার সপ্তাহের, আর সময়ের ব্যবধানও বিবেচনা করতে হবে।")

st.subheader("ধাপ ৫: তোমার সুপারিশ")
rec = st.text_area("কোন ওয়ার্ডে কী করবে আর কেন? হিসাবের সংখ্যা উল্লেখ করো।", height=140, key="inv_rec")
st.write("নিজের লেখা মেলাও:")
checks = [
    st.checkbox("আমি হার ব্যবহার করেছি, শুধু কেসের সংখ্যা নয়", key="inv_c1"),
    st.checkbox("আমি বৃদ্ধির গতি বিবেচনা করেছি", key="inv_c2"),
    st.checkbox("আমি সীমিত বাজেটের কারণে অগ্রাধিকার ঠিক করেছি", key="inv_c3"),
    st.checkbox("আমি ডেটার সীমাবদ্ধতা উল্লেখ করেছি (অল্প সময়, রিপোর্টে দেরি)", key="inv_c4"),
    st.checkbox("আমি কী ঝুঁকি নিচ্ছি তা স্বীকার করেছি", key="inv_c5"),
]
st.progress(sum(checks) / 5)
st.metric("যুক্তির মান", f"{sum(checks)} / 5")
if sum(checks) == 5:
    st.balloons()
st.divider()
st.markdown('<div id="sec-learn"></div>', unsafe_allow_html=True)
st.header("🦠 ডেঙ্গু: ছড়ানো, রোগ, চিকিৎসা ও প্রতিরোধ")

st.markdown("""
<style>
@keyframes hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.2)}}
.stage{display:inline-block;text-align:center;margin:6px 6px;padding:12px 16px;background:#fff;border-radius:14px;box-shadow:0 4px 14px rgba(30,64,175,.12);vertical-align:middle;}
.stage .e{font-size:38px;display:block;animation:hop 2.2s ease-in-out infinite;}
.stage b{color:#1e3a8a;}
.arrow{font-size:26px;color:#2563eb;display:inline-block;animation:pulse 1.6s infinite;vertical-align:middle;}
</style>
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

d1, d2 = st.tabs(["🔄 কীভাবে ছড়ায়", "🩺 রোগ ও চিকিৎসা"])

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
    if brk:
        if brk == "জমা পানি":
            st.success("ঠিক। শুরুতেই থামালে বাকি সব ধাপই আসে না। এটাকে বলে উৎস নিয়ন্ত্রণ।")
        elif brk == "সংক্রমিত মশা (ফগিং)":
            st.warning("কিছুটা কাজে আসে, কিন্তু শুধু উড়ন্ত মশা মরে। লার্ভা থেকে যায়, তাই কয়েক দিনেই আবার মশা আসে।")
        elif brk == "রোগ (চিকিৎসা)":
            st.info("চিকিৎসা প্রাণ বাঁচায়, কিন্তু রোগ হওয়া আটকায় না, আর এর খরচও বেশি।")
        else:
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

    st.subheader("🚨 বিপদচিহ্ন: এগুলো দেখলে এখনই হাসপাতালে")
    st.markdown("""
- তীব্র পেটব্যথা
- বারবার বমি
- মাড়ি বা নাক থেকে রক্ত, কালো পায়খানা বা রক্তবমি
- অস্বাভাবিক দুর্বলতা, অস্থিরতা বা ঝিমুনি
- দ্রুত শ্বাস, হাত পা ঠান্ডা
- প্রস্রাব খুব কমে যাওয়া
""")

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

st.subheader("🏠 তোমার বাড়ির ঝুঁকি স্ক্যানার")
st.write("তোমার বাড়ি বা আশপাশে কোন কোনটা আছে?")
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
picked = st.multiselect("যা আছে বেছে নাও", list(items), key="scan")
risk = sum(items[i] for i in picked)
mx = sum(items.values())
st.progress(min(1.0, risk / mx))
if not picked:
    st.info("কিছু বেছে নিলে ঝুঁকির মাত্রা দেখা যাবে।")
elif risk <= 5:
    st.success("কম ঝুঁকি। তবু সপ্তাহে একবার পরীক্ষা করো।")
elif risk <= 11:
    st.warning("মাঝারি ঝুঁকি। এই সপ্তাহেই পাত্রগুলো খালি করে ঘষে ধুয়ে ফেলো।")
else:
    st.error("উচ্চ ঝুঁকি! এখনই পদক্ষেপ নাও: পানি ফেলো, ঢাকনা দাও, আর প্রতিবেশীদেরও জানাও।")

st.caption("⚕️ এটি শেখার জন্য সাধারণ তথ্য, ডাক্তারের পরামর্শের বিকল্প নয়। অসুস্থ হলে চিকিৎসকের কাছে যান।")
