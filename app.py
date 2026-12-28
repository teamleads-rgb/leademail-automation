import re
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid

import pandas as pd
import streamlit as st

from email_templates import create_email_html

st.set_page_config(page_title="Lead Email Automation", page_icon="📧", layout="wide")

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def safe_value(value, fallback=""):
    try:
        if pd.isna(value):
            return fallback
    except (TypeError, ValueError):
        pass
    value = str(value).strip()
    return value if value else fallback


def personalize_text(template, row):
    values = {
        "first_name": safe_value(row.get("First Name"), "there"),
        "last_name": safe_value(row.get("Last Name"), ""),
        "title": safe_value(row.get("Title"), ""),
        "company": safe_value(row.get("Company Name"), "your business"),
        "company_name": safe_value(row.get("Company Name"), "your business"),
    }
    for key, value in values.items():
        template = template.replace("{" + key + "}", value)
    return template.strip()


def build_html(first_name, company_name, title, plain_body):
    return create_email_html(
        first_name=first_name,
        company_name=company_name,
        title=title,
        plain_body=plain_body,
    )


def send_email(sender_email, app_password, recipient, subject, body, html_body=None):
    """Send a plain-text and optional HTML alternative through Gmail SMTP."""
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = sender_email
        msg["To"] = recipient
        msg["Subject"] = subject
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid()
        msg["Reply-To"] = sender_email

        msg.attach(MIMEText(body or "", "plain", "utf-8"))
        if html_body:
            msg.attach(MIMEText(html_body, "html", "utf-8"))

        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(sender_email, app_password)
            server.sendmail(sender_email, [recipient], msg.as_string())

        return True, ""
    except Exception as exc:
        return False, str(exc)


def parse_suppression_list(raw_text, uploaded_csv=None):
    addresses = set()
    for item in re.split(r"[\s,;]+", raw_text or ""):
        item = item.strip().lower()
        if item and EMAIL_PATTERN.match(item):
            addresses.add(item)

    if uploaded_csv is not None:
        try:
            suppress_df = pd.read_csv(uploaded_csv)
            email_columns = [c for c in suppress_df.columns if str(c).strip().lower() == "email"]
            if email_columns:
                for value in suppress_df[email_columns[0]].dropna().astype(str):
                    value = value.strip().lower()
                    if EMAIL_PATTERN.match(value):
                        addresses.add(value)
        except Exception as exc:
            st.error(f"Could not read suppression CSV: {exc}")

    return addresses


st.title("📧 Lead Email Automation")
st.write(
    "Upload your contact CSV, prepare a personalized email, review both email formats, "
    "and send only to eligible contacts."
)
st.divider()

st.subheader("🔐 Gmail SMTP")
try:
    sender_email = str(st.secrets["GMAIL_ADDRESS"]).strip()
    app_password = str(st.secrets["GMAIL_APP_PASSWORD"]).strip()
    gmail_ready = bool(sender_email and app_password)
except Exception:
    sender_email, app_password, gmail_ready = "", "", False

if gmail_ready:
    st.success(f"Gmail credentials loaded for {sender_email}")
else:
    st.warning(
        "Gmail credentials are not configured. Add GMAIL_ADDRESS and "
        "GMAIL_APP_PASSWORD in Streamlit Cloud → App settings → Secrets."
    )

st.subheader("✉️ Email Template")
subject = st.text_input(
    "Email Subject",
    value="Professional Business Support Services",
)
email_body = st.text_area(
    "Plain-text email body",
    value="""Dear {first_name},

I hope you're doing well.

I'm reaching out to introduce REALGRENO's business support services. We help businesses manage routine operations through bookkeeping, accounting support, data entry, and administrative assistance.

Our services include:

BOOKKEEPING & ACCOUNTING SUPPORT
- Financial transaction recording
- Income and expense tracking
- Accounts payable and receivable
- Invoice and payment tracking

DATA ENTRY & DATA MANAGEMENT
- Data entry and processing
- Spreadsheet management
- CRM data organization

VIRTUAL ASSISTANT SERVICES
- Email management
- Online research
- Appointment scheduling

ADMINISTRATIVE & BACK-OFFICE SUPPORT
- Document management
- Reporting and record maintenance
- Day-to-day administrative assistance

Would you be open to a brief conversation about whether these services could support {company}?

Regards,
Operations Team
REALGRENO
https://www.realgreno.com/""",
    height=360,
)

with st.expander("🎨 HTML email design preview", expanded=True):
    preview_first = st.text_input("Preview first name", value="Alex")
    preview_company = st.text_input("Preview company", value="Example Company")
    preview_title = st.text_input("Preview job title", value="Business Owner")
    preview_row = {
        "First Name": preview_first,
        "Last Name": "",
        "Title": preview_title,
        "Company Name": preview_company,
    }
    preview_plain = personalize_text(email_body, preview_row)
    preview_html = build_html(
        preview_first, preview_company, preview_title, preview_plain
    )
    st.caption("This preview uses the same personalized body and HTML template as the sent email.")
    st.components.v1.html(preview_html, height=760, scrolling=True)

st.divider()
st.subheader("📁 Upload Contacts CSV")
uploaded_file = st.file_uploader("Choose your contacts CSV", type=["csv"])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.success("CSV uploaded successfully.")
        required_columns = ["First Name", "Last Name", "Title", "Company Name", "Email"]
        missing_columns = [c for c in required_columns if c not in df.columns]

        if missing_columns:
            st.error("Missing columns: " + ", ".join(missing_columns))
        else:
            st.metric("Imported rows", len(df))
            st.dataframe(df[required_columns].head(10), use_container_width=True)
            st.info(
                "Email syntax validation does not verify identity, deliverability, or permission. "
                "Only contact people where you have an appropriate permission or lawful basis."
            )

            st.subheader("🚫 Suppression / Opt-out List")
            st.write(
                "Paste opted-out email addresses below, separated by commas or new lines, "
                "or upload a CSV containing an Email column. These addresses will be excluded "
                "from this processing session. Keep your master suppression list safely and "
                "update it whenever someone opts out."
            )
            suppression_text = st.text_area(
                "Opted-out email addresses",
                placeholder="person@example.com\nanother@example.com",
                height=100,
            )
            suppression_file = st.file_uploader(
                "Upload suppression CSV (must contain an Email column)",
                type=["csv"],
                key="suppression_csv",
            )
            suppressed_emails = parse_suppression_list(
                suppression_text, suppression_file
            )

            if st.button("⚙️ Process CSV", use_container_width=True):
                leads = df[required_columns].copy()
                leads["Email"] = leads["Email"].fillna("").astype(str).str.strip().str.lower()

                before = len(leads)
                leads = leads[leads["Email"] != ""].copy()
                empty_removed = before - len(leads)

                before = len(leads)
                leads = leads.drop_duplicates(subset=["Email"]).copy()
                duplicates_removed = before - len(leads)

                leads["Email Valid"] = leads["Email"].apply(
                    lambda value: bool(EMAIL_PATTERN.match(value))
                )
                valid_leads = leads[leads["Email Valid"]].copy()
                invalid_leads = leads[~leads["Email Valid"]].copy()

                valid_leads["Personalized Email"] = valid_leads.apply(
                    lambda row: personalize_text(email_body, row), axis=1
                )

                valid_leads["Suppressed"] = valid_leads["Email"].isin(suppressed_emails)
                eligible_leads = valid_leads[~valid_leads["Suppressed"]].copy()
                suppressed_leads = valid_leads[valid_leads["Suppressed"]].copy()

                st.session_state["valid_leads"] = valid_leads
                st.session_state["eligible_leads"] = eligible_leads
                st.session_state["suppressed_leads"] = suppressed_leads
                st.session_state["invalid_leads"] = invalid_leads
                st.session_state["duplicates_removed"] = duplicates_removed
                st.session_state["empty_removed"] = empty_removed
                st.session_state["suppression_count"] = len(suppressed_emails)
                st.success("CSV processing completed.")

    except Exception as exc:
        st.error(f"Could not process CSV: {exc}")

if "eligible_leads" in st.session_state:
    valid_leads = st.session_state["valid_leads"]
    eligible_leads = st.session_state["eligible_leads"]
    suppressed_leads = st.session_state["suppressed_leads"]
    invalid_leads = st.session_state["invalid_leads"]

    st.divider()
    st.subheader("📊 Processing Results")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Valid syntax", len(valid_leads))
    c2.metric("Eligible after opt-outs", len(eligible_leads))
    c3.metric("Suppressed", len(suppressed_leads))
    c4.metric("Invalid", len(invalid_leads))
    c5.metric("Duplicates removed", st.session_state["duplicates_removed"])

    st.caption(
        f"Empty addresses removed: {st.session_state['empty_removed']} · "
        f"Suppression addresses loaded: {st.session_state['suppression_count']}"
    )

    if not eligible_leads.empty:
        st.subheader("👀 Personalized Email Preview")
        selected_index = st.selectbox(
            "Select a contact",
            range(len(eligible_leads)),
            format_func=lambda i: (
                f"{safe_value(eligible_leads.iloc[i]['First Name'], 'Contact')} — "
                f"{eligible_leads.iloc[i]['Email']}"
            ),
        )
        selected = eligible_leads.iloc[selected_index]
        plain = selected["Personalized Email"]
        html_body = build_html(
            selected["First Name"],
            selected["Company Name"],
            selected["Title"],
            plain,
        )
        st.write(f"**To:** {selected['Email']}")
        st.write(f"**Subject:** {subject}")
        st.text_area("Plain-text version", value=plain, height=220, disabled=True)
        with st.expander("View HTML version"):
            st.components.v1.html(html_body, height=760, scrolling=True)

    if not suppressed_leads.empty:
        with st.expander("Excluded opted-out contacts"):
            st.dataframe(suppressed_leads[["First Name", "Last Name", "Email"]], use_container_width=True)

    if not invalid_leads.empty:
        st.subheader("❌ Invalid Email Addresses")
        st.dataframe(invalid_leads[["First Name", "Last Name", "Email"]], use_container_width=True)

    st.divider()
    st.subheader("🧪 Send a Test Email")
    test_email = st.text_input("Test recipient email address")
    if st.button("📨 Send Test Email"):
        if not gmail_ready:
            st.error("Configure Gmail Secrets first.")
        elif not test_email.strip() or not EMAIL_PATTERN.match(test_email.strip()):
            st.warning("Enter a valid test email address.")
        elif eligible_leads.empty:
            st.warning("No eligible contact is available to use as the test content.")
        else:
            test_lead = eligible_leads.iloc[0]
            plain = test_lead["Personalized Email"]
            html_body = build_html(
                test_lead["First Name"],
                test_lead["Company Name"],
                test_lead["Title"],
                plain,
            )
            ok, error = send_email(
                sender_email, app_password, test_email.strip(), subject, plain, html_body
            )
            if ok:
                st.success("Test email accepted by Gmail SMTP. Check Inbox and Spam to confirm placement.")
            else:
                st.error(f"Email failed: {error}")

    st.divider()
    st.subheader("🚀 Send Campaign")
    st.warning(
        "Send only to contacts with an appropriate permission or lawful basis. "
        "Make sure every opt-out is included in your suppression list before sending."
    )
    confirm = st.checkbox(
        "I have verified recipient eligibility and excluded all opted-out contacts."
    )
    if st.button(
        "🚀 Send Campaign",
        disabled=(not confirm or not gmail_ready or eligible_leads.empty),
        use_container_width=True,
    ):
        progress = st.progress(0)
        status_text = st.empty()
        results = []
        sent = failed = 0
        total = len(eligible_leads)

        for number, (_, row) in enumerate(eligible_leads.iterrows(), start=1):
            plain = row["Personalized Email"]
            html_body = build_html(
                row["First Name"], row["Company Name"], row["Title"], plain
            )
            ok, error = send_email(
                sender_email, app_password, row["Email"], subject, plain, html_body
            )
            status = "SMTP_ACCEPTED" if ok else "FAILED"
            sent += int(ok)
            failed += int(not ok)
            results.append(
                {
                    "First Name": row["First Name"],
                    "Last Name": row["Last Name"],
                    "Company": row["Company Name"],
                    "Email": row["Email"],
                    "Status": status,
                    "Error": error,
                }
            )
            progress.progress(number / total)
            status_text.write(f"Processed {number} / {total}")
            if number < total:
                time.sleep(2)

        results_df = pd.DataFrame(results)
        st.success("Campaign processing completed.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Processed", total)
        c2.metric("SMTP accepted", sent)
        c3.metric("Failed", failed)
        st.dataframe(results_df, use_container_width=True)
        report = results_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Campaign Report",
            report,
            "email_campaign_report.csv",
            "text/csv",
        )
