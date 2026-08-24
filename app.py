import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Lead Email Automation",
    page_icon="📧"
)

st.title("📧 Lead Email Automation")

st.write("Upload your Apollo CSV file.")

uploaded_file = st.file_uploader(
    "Choose CSV file",
    type=["csv"]
)

if uploaded_file:

    df = pd.read_csv(uploaded_file)

    st.success("✅ CSV uploaded successfully!")

    st.metric("Total Leads", len(df))

    if "Email" in df.columns:

        st.success("✅ Email column found")

        st.subheader("Lead Preview")

        columns = [
            "First Name",
            "Last Name",
            "Title",
            "Company Name",
            "Email"
        ]

        available_columns = [
            column for column in columns
            if column in df.columns
        ]

        st.dataframe(
            df[available_columns].head(10),
            use_container_width=True
        )

    else:

        st.error("❌ Email column not found.")
