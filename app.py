import streamlit as st
import pandas as pd
import re

st.set_page_config(
    page_title="Lead Email Automation",
    page_icon="📧",
    layout="wide"
)

st.title("📧 Lead Email Automation")

st.write("Upload your Apollo CSV and start the pipeline.")

uploaded_file = st.file_uploader(
    "Upload Apollo CSV",
    type=["csv"]
)

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

    st.success("✅ CSV uploaded successfully")

    st.metric("Total Leads", len(df))

    required_columns = [
        "First Name",
        "Last Name",
        "Title",
        "Company Name",
        "Email"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        st.error(
            "❌ Missing columns: "
            + ", ".join(missing_columns)
        )

    else:

        st.success("✅ Apollo CSV format detected")

        st.subheader("Lead Preview")

        st.dataframe(
            df[required_columns].head(10),
            use_container_width=True
        )

        if st.button("🚀 Start Pipeline"):

            # Select required data
            leads = df[required_columns].copy()

            # Remove empty emails
            leads = leads.dropna(
                subset=["Email"]
            )

            # Clean emails
            leads["Email"] = (
                leads["Email"]
                .astype(str)
                .str.strip()
                .str.lower()
            )

            # Remove duplicate emails
            before_duplicates = len(leads)

            leads = leads.drop_duplicates(
                subset=["Email"]
            )

            duplicates_removed = (
                before_duplicates - len(leads)
            )

            # Validate emails
            pattern = (
                r"^[A-Za-z0-9._%+-]+@"
                r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
            )

            leads["Email Valid"] = leads[
                "Email"
            ].apply(
                lambda email: bool(
                    re.match(pattern, email)
                )
            )

            valid_leads = leads[
                leads["Email Valid"] == True
            ].copy()

            invalid_leads = leads[
                leads["Email Valid"] == False
            ].copy()

            # Results
            st.success(
                "🎉 Pipeline completed successfully!"
            )

            st.subheader("📊 Pipeline Results")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Leads",
                len(df)
            )

            col2.metric(
                "Valid Emails",
                len(valid_leads)
            )

            col3.metric(
                "Invalid Emails",
                len(invalid_leads)
            )

            col4.metric(
                "Duplicates Removed",
                duplicates_removed
            )

            # Valid leads
            st.subheader(
                "✅ Leads Ready for Email"
            )

            st.dataframe(
                valid_leads[
                    [
                        "First Name",
                        "Last Name",
                        "Title",
                        "Company Name",
                        "Email"
                    ]
                ],
                use_container_width=True
            )

            # Invalid leads
            if len(invalid_leads) > 0:

                st.subheader(
                    "❌ Invalid Email Addresses"
                )

                st.dataframe(
                    invalid_leads[
                        [
                            "First Name",
                            "Last Name",
                            "Email"
                        ]
                    ],
                    use_container_width=True
                )
