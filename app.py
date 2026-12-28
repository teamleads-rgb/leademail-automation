import re
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import pandas as pd
import streamlit as st

from email_templates import create_email_html

st.set_page_config(page_title="Lead Email Automation", page_icon="📧", layout="wide")


def safe_value(value, fallback=""):
    if pd.isna(value):
        return fallback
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
    return template


def send_email(sender_email, app_password, recipient, subject, body, html_body=None):
    """Send HTML and plain-text alternatives through Gmail SMTP."""
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = sender_email
        msg["To"] = recipient
        msg["Subject"] = subject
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


st.title("📧 Lead Email Automation")
st.write("Upload your contact CSV, prepare a personalized email, preview it, and send messages to contacts you are authorized to contact.")
st.divider()

st.subheader("🔐 Gmail SMTP")
try:
    sender_email = st.secrets["GMAIL_ADDRESS"]
    app_password = st.secrets["GMAIL_APP_PASSWORD"]
    gmail_ready = bool(sender_email and app_password)
except Exception:
    sender_email, app_password, gmail_ready = "", "", False

if gmail_ready:
    st.success(f"Gmail credentials loaded for {sender_email}")
else:
    st.warning("Gmail credentials are not configured. Add GMAIL_ADDRESS and GMAIL_APP_PASSWORD in Streamlit Cloud → App settings → Secrets.")

st.subheader("✉️ Email Template")
subject = st.text_input("Email Subject", value="Professional Business Support Services")
email_body = st.text_area(
    "Plain-text email body",
    value="""Dear {first_name},

I hope you're doing well.

I'm reaching out to introduce our professional business support services. We help businesses manage routine operations through reliable bookkeeping, accounting, data entry, and administrative assistance.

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
https://www.realgreno.com/

If you do not want further business emails from us, please use our unsubscribe process.""",
    height=360,
)

with st.expander("🎨 HTML email design preview", expanded=True):
    preview_first = st.text_input("Preview first name", value="Alex")
    preview_company = st.text_input("Preview company", value="Example Company")
    preview_title = st.text_input("Preview job title", value="Business Owner")
    preview_html = create_email_html(preview_first, preview_company, preview_title)
    st.caption("Preview only. Email clients may render small differences.")
    st.components.v1.html(preview_html, height=760, scrolling=True)

st.divider()
st.subheader("📁 Upload Contacts CSV")
uploaded_file = st.file_uploader("Choose your CSV file", type=["csv"])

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
            st.info("Email syntax validation does not prove identity, deliverability, or permission to receive messages. Only contact recipients where you have an appropriate permission or lawful basis.")
            if st.button("⚙️ Process CSV", use_container_width=True):
                leads = df[required_columns].copy()
                before = len(leads)
                leads = leads.dropna(subset=["Email"])
                empty_removed = before - len(leads)
                leads["Email"] = leads["Email"].astype(str).str.strip().str.lower()
                before = len(leads)
                leads = leads.drop_duplicates(subset=["Email"]).copy()
                duplicates_removed = before - len(leads)
                pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
                leads["Email Valid"] = leads["Email"].apply(lambda x: bool(re.match(pattern, x)))
                valid_leads = leads[leads["Email Valid"]].copy()
                invalid_leads = leads[~leads["Email Valid"]].copy()
                valid_leads["Personalized Email"] = valid_leads.apply(lambda row: personalize_text(email_body, row), axis=1)
                st.session_state["valid_leads"] = valid_leads
                st.session_state["invalid_leads"] = invalid_leads
                st.session_state["duplicates_removed"] = duplicates_removed
                st.session_state["empty_removed"] = empty_removed
                st.success("CSV processing completed.")
    except Exception as exc:
        st.error(f"Could not process CSV: {exc}")

if "valid_leads" in st.session_state:
    valid_leads = st.session_state["valid_leads"]
    invalid_leads = st.session_state["invalid_leads"]
    st.divider()
    st.subheader("📊 Processing Results")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Valid email syntax", len(valid_leads))
    c2.metric("Invalid email syntax", len(invalid_leads))
    c3.metric("Duplicates removed", st.session_state["duplicates_removed"])
    c4.metric("Empty emails removed", st.session_state["empty_removed"])
    st.caption("Valid email syntax is not proof of consent or inbox delivery.")
    st.subheader("✅ Valid Email Syntax")
    st.dataframe(valid_leads[["First Name", "Last Name", "Title", "Company Name", "Email"]], use_container_width=True)

    if not valid_leads.empty:
        st.subheader("👀 Personalized Email Preview")
        selected_index = st.selectbox("Select a contact", range(len(valid_leads)), format_func=lambda i: f"{safe_value(valid_leads.iloc[i]['First Name'], 'Contact')} — {valid_leads.iloc[i]['Email']}")
        selected = valid_leads.iloc[selected_index]
        plain = selected["Personalized Email"]
        html_body = create_email_html(selected["First Name"], selected["Company Name"], selected["Title"], plain)
        st.write(f"**To:** {selected['Email']}")
        st.write(f"**Subject:** {subject}")
        st.text_area("Plain-text version", value=plain, height=220, disabled=True)
        with st.expander("View HTML version"):
            st.components.v1.html(html_body, height=760, scrolling=True)

    if not invalid_leads.empty:
        st.subheader("❌ Invalid Email Addresses")
        st.dataframe(invalid_leads[["First Name", "Last Name", "Email"]], use_container_width=True)

    st.divider()
    st.subheader("🧪 Send a Test Email")
    test_email = st.text_input("Test recipient email address")
    if st.button("📨 Send Test Email"):
        if not gmail_ready:
            st.error("Configure Gmail Secrets first.")
        elif not test_email.strip():
            st.warning("Enter a test recipient email address.")
        elif not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", test_email.strip()):
            st.warning("Enter a valid test email address.")
        else:
            test_lead = valid_leads.iloc[0]
            plain = test_lead["Personalized Email"]
            html_body = create_email_html(test_lead["First Name"], test_lead["Company Name"], test_lead["Title"], plain)
            ok, error = send_email(sender_email, app_password, test_email.strip(), subject, plain, html_body)
            if ok:
                st.success("Test email accepted by SMTP. Check Inbox and Spam to confirm placement.")
            else:
                st.error(f"Email failed: {error}")

    st.divider()
    st.subheader("🚀 Send Campaign")
    st.warning("Only send to contacts where you have documented permission or another appropriate lawful basis. Exclude pending, unverified, suppressed, and opted-out contacts.")
    st.caption("This CSV workflow checks email syntax only; it does not independently verify consent or connect to a suppression list.")
    confirm = st.checkbox("I have verified every selected recipient is eligible and all opt-outs are excluded.")
    if st.button("🚀 Send Campaign", disabled=not confirm, use_container_width=True):
        if not gmail_ready:
            st.error("Configure Gmail Secrets first.")
        elif valid_leads.empty:
            st.warning("There are no valid email addresses.")
        else:
            progress = st.progress(0)
            status_text = st.empty()
            results = []
            sent = failed = 0
            total = len(valid_leads)
            for number, (_, row) in enumerate(valid_leads.iterrows(), start=1):
                plain = row["Personalized Email"]
                html_body = create_email_html(row["First Name"], row["Company Name"], row["Title"], plain)
                ok, error = send_email(sender_email, app_password, row["Email"], subject, plain, html_body)
                status = "SENT" if ok else "FAILED"
                sent += int(ok)
                failed += int(not ok)
                results.append({"First Name": row["First Name"], "Last Name": row["Last Name"], "Company": row["Company Name"], "Email": row["Email"], "Status": status, "Error": error})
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
            st.download_button("⬇️ Download Campaign Report", report, "email_campaign_report.csv", "text/csv")
