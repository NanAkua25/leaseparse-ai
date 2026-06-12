import streamlit as st
import pandas as pd
from lease_parser import extract_text_from_pdf, parse_lease_with_gpt, flag_risks
import json

st.set_page_config(page_title="LeaseParse AI", layout="wide")
st.title("LeaseParse AI: Lease Abstraction Agent")
st.caption("Upload a commercial lease PDF → Get structured data in 45 seconds")

uploaded_file = st.file_uploader("Upload Lease PDF", type="pdf")

if uploaded_file:
    with st.spinner("Reading PDF..."):
        lease_text = extract_text_from_pdf(uploaded_file)
        st.success(f"Extracted {len(lease_text)} characters")

    if st.button("Run AI Abstraction"):
        with st.spinner("GPT-4 analyzing lease..."):
            result = parse_lease_with_gpt(lease_text)
            risks = flag_risks(result)

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Extracted Lease Terms")
            st.json(result)
        with col2:
            st.subheader("Risk Flags")
            if risks:
                for risk in risks: st.error(risk)
            else: st.success("No major risks detected")

        df = pd.DataFrame([result])
        st.download_button("Download Excel", df.to_csv(index=False), "lease_abstract.csv")