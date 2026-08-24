import streamlit as st
import pandas as pd
import re
import smtplib
import time

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="Lead Email Automation",
    page_icon="📧",
    layout="wide"
)


# ==================================================
# EMAIL SENDER FUNCTION
# ==================================================

def send_email(
    sender_email,
    app_password,
    recipient,
    subject,
    body
):

    try:

        msg = MIMEMultipart()

        msg["From"] = sender_email
        msg["To"] = recipient
        msg["Subject"] = subject

        msg.attach(
            MIMEText(body, "plain")
        )

        server = smtplib.SMTP(
            "smtp.gmail.com",
            587
        )

        server.starttls()

        server.login(
            sender_email,
            app_password
        )

        server.sendmail(
            sender_email,
            recipient,
            msg.as_string()
        )

        server.quit()

        return True, ""

    except Exception as e:

        return False, str(e)


# ==================================================
# HEADER
# ==================================================

st.title("📧 Lead Email Automation")

st.write(
    "Upload your Apollo CSV, prepare your email, "
    "preview it, and send your campaign."
)

st.divider()


# ==================================================
# GMAIL SETTINGS
# ==================================================

try:

    sender_email = st.secrets["GMAIL_ADDRESS"]
    app_password = st.secrets["GMAIL_APP_PASSWORD"]

    gmail_ready = True

except Exception:

    gmail_ready = False

    st.warning(
        "⚠️ Gmail credentials are not configured yet."
    )


# ==================================================
# EMAIL TEMPLATE
# ==================================================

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


# ==================================================
# CSV UPLOAD
# ==================================================

st.subheader("📁 Upload Apollo CSV")

uploaded_file = st.file_uploader(
    "Choose your Apollo CSV",
    type=["csv"]
)


# ==================================================
# PROCESS CSV
# ==================================================

if uploaded_file is not None:

    try:

        df = pd.read_csv(
            uploaded_file
        )

        st.success(
            "✅ CSV uploaded successfully!"
        )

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

            st.metric(
                "Total Leads",
                len(df)
            )

            # ------------------------------------------
            # PREVIEW
            # ------------------------------------------

            st.subheader(
                "👥 Lead Preview"
            )

            st.dataframe(
                df[
                    required_columns
                ].head(10),
                use_container_width=True
            )

            # ------------------------------------------
            # START PIPELINE
            # ------------------------------------------

            if st.button(
                "🚀 Start Pipeline",
                use_container_width=True
            ):

                with st.spinner(
                    "Processing leads..."
                ):

                    leads = df[
                        required_columns
                    ].copy()

                    # Remove empty emails

                    before_clean = len(
                        leads
                    )

                    leads = leads.dropna(
                        subset=["Email"]
                    )

                    empty_removed = (
                        before_clean
                        - len(leads)
                    )

                    # Clean emails

                    leads["Email"] = (
                        leads["Email"]
                        .astype(str)
                        .str.strip()
                        .str.lower()
                    )

                    # Remove duplicates

                    before_duplicates = (
                        len(leads)
                    )

                    leads = (
                        leads
                        .drop_duplicates(
                            subset=["Email"]
                        )
                    )

                    duplicates_removed = (
                        before_duplicates
                        - len(leads)
                    )

                    # Validate emails

                    pattern = (
                        r"^[A-Za-z0-9._%+-]+@"
                        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
                    )

                    leads[
                        "Email Valid"
                    ] = leads[
                        "Email"
                    ].apply(
                        lambda email:
                        bool(
                            re.match(
                                pattern,
                                email
                            )
                        )
                    )

                    # Separate leads

                    valid_leads = leads[
                        leads["Email Valid"]
                    ].copy()

                    invalid_leads = leads[
                        ~leads["Email Valid"]
                    ].copy()

                    # Personalize emails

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
                                and str(
                                    row["First Name"]
                                ).strip()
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

                    # Save results

                    st.session_state[
                        "valid_leads"
                    ] = valid_leads

                    st.session_state[
                        "invalid_leads"
                    ] = invalid_leads

                    st.session_state[
                        "duplicates_removed"
                    ] = duplicates_removed

                    st.session_state[
                        "empty_removed"
                    ] = empty_removed

                st.success(
                    "🎉 Pipeline processing completed!"
                )

    except Exception as e:

        st.error(
            f"❌ Error processing CSV: {e}"
        )


# ==================================================
# SHOW RESULTS
# ==================================================

if "valid_leads" in st.session_state:

    valid_leads = st.session_state[
        "valid_leads"
    ]

    invalid_leads = st.session_state[
        "invalid_leads"
    ]

    duplicates_removed = st.session_state[
        "duplicates_removed"
    ]

    empty_removed = st.session_state[
        "empty_removed"
    ]

    st.divider()

    st.subheader(
        "📊 Pipeline Results"
    )

    # ----------------------------------------------
    # KPI CARDS
    # ----------------------------------------------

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

    st.metric(
        "Empty Emails Removed",
        empty_removed
    )

    # ----------------------------------------------
    # VALID LEADS
    # ----------------------------------------------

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

    # ----------------------------------------------
    # EMAIL PREVIEW
    # ----------------------------------------------

    if len(valid_leads) > 0:

        st.subheader(
            "👀 Personalized Email Preview"
        )

        selected_index = st.selectbox(
            "Select a lead",

            range(
                len(valid_leads)
            ),

            format_func=lambda i:

            (
                f"{valid_leads.iloc[i]['First Name']} "
                f"— "
                f"{valid_leads.iloc[i]['Email']}"
            )
        )

        selected_lead = (
            valid_leads.iloc[
                selected_index
            ]
        )

        st.write(
            f"**To:** "
            f"{selected_lead['Email']}"
        )

        st.write(
            f"**Subject:** {subject}"
        )

        st.text_area(
            "Email Preview",

            value=selected_lead[
                "Personalized Email"
            ],

            height=350,

            disabled=True
        )

    # ----------------------------------------------
    # INVALID EMAILS
    # ----------------------------------------------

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

    # ----------------------------------------------
    # TEST EMAIL
    # ----------------------------------------------

    st.divider()

    st.subheader(
        "🧪 Send Test Email"
    )

    test_email = st.text_input(
        "Your test email address"
    )

    if st.button(
        "📨 Send Test Email"
    ):

        if not gmail_ready:

            st.error(
                "❌ Configure Gmail Secrets first."
            )

        elif not test_email:

            st.warning(
                "Enter your email address."
            )

        else:

            test_lead = (
                valid_leads.iloc[0]
            )

            test_body = (
                test_lead[
                    "Personalized Email"
                ]
            )

            success, error = send_email(

                sender_email,

                app_password,

                test_email,

                subject,

                test_body
            )

            if success:

                st.success(
                    "✅ Test email sent successfully!"
                )

            else:

                st.error(
                    f"❌ Email failed: {error}"
                )

    # ----------------------------------------------
    # BULK CAMPAIGN
    # ----------------------------------------------

    st.divider()

    st.subheader(
        "🚀 Send Campaign"
    )

    st.warning(
        "Review the recipient list and email "
        "content before sending. Only contact "
        "recipients where you have a lawful basis "
        "and honor applicable unsubscribe rules."
    )

    confirm = st.checkbox(
        "I have reviewed the recipient list and email."
    )

    if st.button(
        "🚀 Send Campaign",
        disabled=not confirm,
        use_container_width=True
    ):

        if not gmail_ready:

            st.error(
                "❌ Configure Gmail Secrets first."
            )

        else:

            progress = st.progress(0)

            status_text = st.empty()

            results = []

            sent = 0

            failed = 0

            total = len(
                valid_leads
            )

            for number, (
                index,
                row
            ) in enumerate(
                valid_leads.iterrows(),
                start=1
            ):

                success, error = send_email(

                    sender_email,

                    app_password,

                    row["Email"],

                    subject,

                    row[
                        "Personalized Email"
                    ]
                )

                if success:

                    status = "SENT"

                    sent += 1

                else:

                    status = "FAILED"

                    failed += 1

                results.append({

                    "First Name":
                    row["First Name"],

                    "Last Name":
                    row["Last Name"],

                    "Company":
                    row["Company Name"],

                    "Email":
                    row["Email"],

                    "Status":
                    status,

                    "Error":
                    error

                })

                progress.progress(
                    number / total
                )

                status_text.write(
                    f"Processed {number} "
                    f"/ {total}"
                )

                time.sleep(2)

            results_df = pd.DataFrame(
                results
            )

            st.success(
                "🎉 Campaign completed!"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Processed",
                total
            )

            col2.metric(
                "Sent",
                sent
            )

            col3.metric(
                "Failed",
                failed
            )

            st.subheader(
                "📋 Campaign Results"
            )

            st.dataframe(
                results_df,
                use_container_width=True
            )

            # Download report

            report = (
                results_df
                .to_csv(
                    index=False
                )
                .encode("utf-8")
            )

            st.download_button(
                "⬇️ Download Campaign Report",
                report,
                "email_campaign_report.csv",
                "text/csv"
            )
