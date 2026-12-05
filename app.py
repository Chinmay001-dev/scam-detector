"""Internship Scam Detector - Streamlit app.

Paste an internship email or job posting, get a fraud probability plus the
specific red flags that make it look risky.

Run:
    streamlit run app.py
"""
import joblib
import streamlit as st

from cross_check import cross_check
from flags import find_red_flags

st.set_page_config(page_title="Internship Scam Detector", page_icon="🛡️")


@st.cache_resource
def load_model():
    return joblib.load("model.pkl")


st.title("Internship Scam Detector")
st.write(
    "Paste an internship email or job posting below. "
    "The model scores its fraud risk, and the red-flag check explains the verdict in plain language."
)

text = st.text_area(
    "Internship posting or email text",
    height=250,
    placeholder="Paste the full message here, including the sender's email address...",
)

if st.button("Check this posting", type="primary") and text.strip():
    prob = float(load_model().predict_proba([text])[0][1])
    st.subheader(f"Fraud probability: {prob:.0%}")
    st.progress(min(max(prob, 0.0), 1.0))

    if prob >= 0.5:
        st.error("High risk: this looks like a scam posting. Do not pay or share personal details.")
    elif prob >= 0.25:
        st.warning("Medium risk: proceed carefully and verify the company independently.")
    else:
        st.success("Low risk: no strong scam patterns found.")

    st.subheader("Red flags found")
    flags = find_red_flags(text)
    if flags:
        for flag in flags:
            st.markdown(f"- {flag}")
    else:
        st.write("No rule-based red flags detected.")

    st.subheader("Cross-verification")
    st.caption("Compares the sender's domain with every link in the message - offline, no web lookups.")
    mismatches = cross_check(text)
    if mismatches:
        for item in mismatches:
            st.markdown(f"- {item}")
    else:
        st.write("Sender and link domains are consistent.")

    st.caption(
        "A low score is not a guarantee. Never pay a fee for an internship, "
        "and never share OTPs, bank details or ID documents with a recruiter."
    )
