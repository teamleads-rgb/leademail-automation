import streamlit as st
import pandas as pd
import re

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Lead Email Automation",
    page_icon="📧",
    layout="wide"
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📧 Lead Email Automation")
st.write(
    "Upload your Apollo CSV, prepare your email, "
    "and process your leads."
)

st.divider()

# --------------------------------------------------
# EMAIL TEMPLATE
# --------------------------------------------------

st.subheader("📧 Email Template")

subject = st.text_input(
    "Email Subject",
    value="Professional Web Development & UI/UX Design Services"
)

email_body = st.text_area(
    "Email Body",
    value="""Dear {first_name},

I hope you’re doing well.

I’m reaching out to introduce my web development, web design, and UI/UX design services. I help businesses create modern, responsive, user-friendly websites that not only look professional but also provide a smooth experience for their customers.

My services include:

• Custom Website Design & Development
• Responsive & Mobile-Friendly Websites
• UI/UX Design & Prototyping
• Landing Page Design
• Business & Portfolio Websites
• WordPress / CMS Development
• Website Redesign & Performance Improvements

I’d be happy to understand your current website requirements or any upcoming project you may have and discuss how I can help bring your ideas to life.

If you’re currently planning a new website, redesign, or UI/UX project, I’d love to connect and discuss it with you.

Looking forward to hearing from you.

Best regards,
DEVENDER
Web Developer | Web Designer | UI/UX Designer
+91 7425897136
devender.webdev@gmail.com""",
    height=400
)

st.divider()

# --------------------------------------------------
# CSV UPLOAD
# --------------------------------------------------

st.subheader("📁 Upload Apollo CSV")

uploaded_file = st.file_uploader(
    "Choose your Apollo CSV file",
    type=["csv"]
)

# --------------------------------------------------
# PROCESS CSV
# --------------------------------------------------

if uploaded_file is not None:

    try:

        df = pd.read_csv(uploaded_file)

        st.success("✅ CSV uploaded successfully!")

        # ------------------------------------------
        # REQUIRED COLUMNS
        # ------------------------------------------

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

            # --------------------------------------
            # BASIC INFORMATION
            # --------------------------------------

            st.subheader("📊 CSV Information")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Leads",
                len(df)
            )

            col2.metric(
                "Columns",
                len(df.columns)
            )

            col3.metric(
                "Email Column",
                "Found ✅"
            )

            # --------------------------------------
            # LEAD PREVIEW
            # --------------------------------------

            st.subheader("👥 Lead Preview")

            st.dataframe(
                df[
                    [
                        "First Name",
                        "Last Name",
                        "Title",
                        "Company Name",
                        "Email"
                    ]
                ].head(10),
                use_container_width=True
            )

            # --------------------------------------
            # START PIPELINE
            # --------------------------------------

            if st.button(
                "🚀 Start Pipeline",
                use_container_width=True
            ):

                with st.spinner(
                    "Processing your leads..."
                ):

                    # Select required columns
                    leads = df[
                        required_columns
                    ].copy()

                    # ------------------------------
                    # REMOVE EMPTY EMAILS
                    # ------------------------------

                    before_cleaning = len(leads)

                    leads = leads.dropna(
                        subset=["Email"]
                    )

                    empty_emails_removed = (
                        before_cleaning - len(leads)
                    )

                    # ------------------------------
                    # CLEAN EMAILS
                    # ------------------------------

                    leads["Email"] = (
                        leads["Email"]
                        .astype(str)
                        .str.strip()
                        .str.lower()
                    )

                    # ------------------------------
                    # REMOVE DUPLICATES
                    # ------------------------------

                    before_duplicates = len(leads)

                    leads = leads.drop_duplicates(
                        subset=["Email"]
                    )

                    duplicates_removed = (
                        before_duplicates
                        - len(leads)
                    )

                    # ------------------------------
                    # VALIDATE EMAILS
                    # ------------------------------

                    email_pattern = (
                        r"^[A-Za-z0-9._%+-]+@"
                        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
                    )

                    leads["Email Valid"] = (
                        leads["Email"].apply(
                            lambda email:
                            bool(
                                re.match(
                                    email_pattern,
                                    email
                                )
                            )
                        )
                    )

                    # ------------------------------
                    # SEPARATE VALID / INVALID
                    # ------------------------------

                    valid_leads = leads[
                        leads["Email Valid"] == True
                    ].copy()

                    invalid_leads = leads[
                        leads["Email Valid"] == False
                    ].copy()

                    # ------------------------------
                    # PERSONALIZE EMAIL
                    # ------------------------------

                    valid_leads[
                        "Personalized Email"
                    ] = valid_leads.apply(
                        lambda row:
                        email_body.format(
                            first_name=(
                                row["First Name"]
                                if pd.notna(
                                    row["First Name"]
                                )
                                else "there"
                            ),
                            title=(
                                row["Title"]
                                if pd.notna(
                                    row["Title"]
                                )
                                else ""
                            ),
                            company=(
                                row["Company Name"]
                                if pd.notna(
                                    row["Company Name"]
                                )
                                else "your company"
                            )
                        ),
                        axis=1
                    )

                # ----------------------------------
                # SUCCESS MESSAGE
                # ----------------------------------

                st.success(
                    "🎉 Pipeline processing completed!"
                )

                # ----------------------------------
                # RESULTS DASHBOARD
                # ----------------------------------

                st.subheader(
                    "📊 Pipeline Results"
                )

                col1, col2, col3, col4 = (
                    st.columns(4)
                )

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

                # ----------------------------------
                # ADDITIONAL STATS
                # ----------------------------------

                col5, col6 = st.columns(2)

                col5.metric(
                    "Empty Emails Removed",
                    empty_emails_removed
                )

                col6.metric(
                    "Ready for Email",
                    len(valid_leads)
                )

                # ----------------------------------
                # VALID LEADS
                # ----------------------------------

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

                # ----------------------------------
                # EMAIL PREVIEW
                # ----------------------------------

                if len(valid_leads) > 0:

                    st.subheader(
                        "👀 Personalized Email Preview"
                    )

                    selected_index = st.selectbox(
                        "Select a lead to preview",
                        range(
                            len(valid_leads)
                        ),
                        format_func=lambda x:
                        f"{valid_leads.iloc[x]['First Name']} - "
                        f"{valid_leads.iloc[x]['Email']}"
                    )

                    selected_lead = (
                        valid_leads.iloc[
                            selected_index
                        ]
                    )

                    preview_email = (
                        selected_lead[
                            "Personalized Email"
                        ]
                    )

                    st.markdown(
                        f"**To:** "
                        f"{selected_lead['Email']}"
                    )

                    st.markdown(
                        f"**Subject:** {subject}"
                    )

                    st.text_area(
                        "Email Preview",
                        value=preview_email,
                        height=350,
                        disabled=True
                    )

                # ----------------------------------
                # INVALID EMAILS
                # ----------------------------------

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

                # ----------------------------------
                # DOWNLOAD RESULTS
                # ----------------------------------

                st.subheader(
                    "📥 Download Results"
                )

                result_csv = valid_leads.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="⬇️ Download Valid Leads",
                    data=result_csv,
                    file_name="valid_leads.csv",
                    mime="text/csv"
                )

    except Exception as e:

        st.error(
            f"❌ Something went wrong: {e}"
        )
