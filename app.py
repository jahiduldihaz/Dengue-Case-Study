import streamlit as st
import pandas as pd
import numpy as np

st.title("ঢাকার ডেঙ্গু আউটব্রেক: কেস স্টাডি")
st.caption("তৈরি করেছেন: তোমার নাম, নর্থ সাউথ ইউনিভার্সিটি")

with st.sidebar:
    st.header("শিক্ষকদের জন্য")
    st.write("নিজের ডেটা আপলোড করুন। প্রথম কলামে সপ্তাহ, বাকি কলামে এলাকার নাম ও কেস সংখ্যা।")
    up = st.file_uploader("সিএসভি ফাইল", type="csv")

if up is not None:
    data = pd.read_csv(up, index_col=0)
    st.success("আপনার ডেটা ব্যবহার হচ্ছে।")
else:
    st.info("এই ডেটা শেখার জন্য বানানো, আসল রিপোর্ট নয়।")
    wards = ["মিরপুর", "মোহাম্মদপুর", "ধানমন্ডি", "বাড্ডা", "যাত্রাবাড়ী"]
    rng = np.random.default_rng(7)
    weeks = np.arange(1, 13)
    data = pd.DataFrame(
        {w: (rng.integers(2, 10, 12) + weeks * rng.integers(1, 6)) for w in wards},
        index=weeks,
    )

if "score" not in st.session_state:
    st.session_state.score = 0

area = st.selectbox("এলাকা বেছে নাও", list(data.columns))
last = int(data.index.max())
upto = st.slider("কত সপ্তাহ পর্যন্ত দেখবে", int(data.index.min()), last, min(6, last))
st.line_chart(data[area].loc[:upto])
st.write("এই সপ্তাহে কেস:", int(data[area].loc[upto]))

choice = st.radio(
    "তুমি কী ব্যবস্থা নেবে?",
    ["ফগিং", "জমা পানি পরিষ্কার অভিযান", "সচেতনতা প্রচার"],
)
if st.button("সিদ্ধান্ত জমা দাও"):
    if choice == "জমা পানি পরিষ্কার অভিযান":
        st.session_state.score += 10
        st.success("ভালো সিদ্ধান্ত। লার্ভা মূল উৎসেই শেষ হবে। +১০")
    elif choice == "সচেতনতা প্রচার":
        st.session_state.score += 5
        st.info("কাজে লাগবে, তবে একা যথেষ্ট নয়। +৫")
    else:
        st.warning("ফগিং শুধু বড় মশা মারে, লার্ভা থাকে। +০")

st.metric("তোমার স্কোর", st.session_state.score)
