import streamlit as st
import pandas as pd
import numpy as np

st.title("ঢাকার ডেঙ্গু আউটব্রেক: কেস স্টাডি")
st.caption("তৈরি করেছেন: তোমার নাম, নর্থ সাউথ ইউনিভার্সিটি")
st.info("এই ডেটা শেখার জন্য বানানো, আসল রিপোর্ট নয়।")

wards = ["মিরপুর", "মোহাম্মদপুর", "ধানমন্ডি", "বাড্ডা", "যাত্রাবাড়ী"]
rng = np.random.default_rng(7)
weeks = np.arange(1, 13)
data = pd.DataFrame(
    {w: (rng.integers(2, 10, 12) + weeks * rng.integers(1, 6)) for w in wards},
    index=weeks,
)

ward = st.selectbox("ওয়ার্ড বেছে নাও", wards)
upto = st.slider("কত সপ্তাহ পর্যন্ত দেখবে", 1, 12, 6)
st.line_chart(data[ward].loc[:upto])
st.write("এই সপ্তাহে কেস:", int(data[ward].loc[upto]))

choice = st.radio(
    "তুমি কী ব্যবস্থা নেবে?",
    ["ফগিং", "জমা পানি পরিষ্কার অভিযান", "সচেতনতা প্রচার"],
)
if st.button("সিদ্ধান্ত জমা দাও"):
    if choice == "জমা পানি পরিষ্কার অভিযান":
        st.success("ভালো সিদ্ধান্ত। এডিস মশার লার্ভা মূল উৎসেই শেষ হবে।")
    elif choice == "সচেতনতা প্রচার":
        st.info("কাজে লাগবে, তবে একা যথেষ্ট নয়।")
    else:
        st.warning("ফগিং শুধু বড় মশা মারে, লার্ভা থাকে। এটা একা কাজ করে না।")
