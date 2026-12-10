import glob
import os
import streamlit as st
from src.analyzer import analyze

st.set_page_config(page_title="Phishing Email Investigator", layout="wide")
st.title("🎣 Phishing Email Detector & Investigator")
st.caption("Header analysis + URL analysis + ML text classification → risk score and IOCs")

samples = {os.path.basename(p): open(p, encoding="utf-8").read()
           for p in sorted(glob.glob("samples/*.txt"))}
choice = st.selectbox("Load a sample email (or paste your own below)", ["(none)"] + list(samples))
default_text = samples.get(choice, "")

raw = st.text_area("Paste the raw email here (include the From:, Reply-To: and Subject: lines)",
                   value=default_text, height=260)

if st.button("🔍 Analyze email", type="primary") and raw.strip():
    r = analyze(raw)

    c1, c2, c3 = st.columns(3)
    c1.metric("Risk score", f"{r['score']} / 100")
    c2.metric("Verdict", r["verdict"])
    c3.metric("ML phishing probability", f"{r['ml_prob']:.0%}" if r["ml_prob"] is not None else "n/a")
    st.progress(r["score"] / 100)

    st.subheader("Why this score?")
    if r["findings"]:
        st.table({"Finding": [f for f, _ in r["findings"]],
                  "Points": [p for _, p in r["findings"]]})
    else:
        st.write("No suspicious indicators found.")

    st.subheader("Indicators of Compromise (defanged)")
    st.code("\n".join(r["iocs"]) if r["iocs"] else "None found")

    with st.expander("Parsed headers"):
        st.write({"From": r["sender"], "Reply-To": r["reply_to"], "Subject": r["subject"]})