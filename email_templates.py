import re
from html import escape


SECTION_HEADINGS = [
    "BOOKKEEPING & ACCOUNTING SUPPORT",
    "DATA ENTRY & DATA MANAGEMENT",
    "VIRTUAL ASSISTANT SERVICES",
    "ADMINISTRATIVE & BACK-OFFICE SUPPORT",
]


def _normalize_body(plain_body: str) -> str:
    """Recover section and bullet breaks even if the editor supplied flattened text."""
    text = (plain_body or "").replace("\r\n", "\n").replace("\r", "\n").strip()

    # Remove a leading personalized greeting if it is still present in old session data.
    text = re.sub(r"^\s*Dear\s+[^,\n]+,\s*", "", text, flags=re.IGNORECASE)

    # If text was flattened into one line, restore breaks before known section headings.
    for heading in SECTION_HEADINGS:
        text = re.sub(
            rf"\s*{re.escape(heading)}\s*",
            "\n\n" + heading + "\n",
            text,
            flags=re.IGNORECASE,
        )

    # Restore bullet lines where hyphens were pasted inline between list items.
    bullet_starts = [
        "Financial transaction recording",
        "Income and expense tracking",
        "Accounts payable and receivable",
        "Invoice and payment tracking",
        "Data entry and processing",
        "Spreadsheet management",
        "CRM data organization",
        "Email management",
        "Online research",
        "Appointment scheduling",
        "Document management",
        "Reporting and record maintenance",
        "Day-to-day administrative assistance",
    ]
    for item in bullet_starts:
        text = re.sub(
            rf"\s*-\s*(?={re.escape(item)})",
            "\n- ",
            text,
            flags=re.IGNORECASE,
        )

    # Keep the closing on separate lines even if pasted as one continuous sentence.
    text = re.sub(r"\s*Best regards,?\s*", "\n\nBest regards,\n", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*Devender\s*", "\nDevender\n", text)
    text = re.sub(r"\s*Business Support Services\s*$", "\nBusiness Support Services", text, flags=re.IGNORECASE)

    return text.strip()


def _format_message(plain_body: str) -> str:
    """Render paragraphs, section headings and bullet lists as email-safe HTML."""
    text = _normalize_body(plain_body)
    chunks = []
    bullets = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            items = "".join(
                '<li style="margin:0 0 7px 0;padding:0;color:#344054;line-height:1.65;">'
                + item
                + "</li>"
                for item in bullets
            )
            chunks.append(
                '<ul style="margin:8px 0 18px 22px;padding:0;">'
                + items
                + "</ul>"
            )
            bullets = []

    for raw in text.split("\n"):
        line = raw.strip()

        if not line:
            flush_bullets()
            continue

        if line.startswith(("-", "•", "–")):
            bullets.append(escape(line.lstrip("-•– ").strip()))
            continue

        flush_bullets()

        if line.upper() in SECTION_HEADINGS or line.endswith(":"):
            heading = line[:-1] if line.endswith(":") else line
            chunks.append(
                '<p style="margin:22px 0 10px;font-size:14px;line-height:1.5;'
                'font-weight:700;color:#172033;">'
                + escape(heading)
                + "</p>"
            )
        else:
            chunks.append(
                '<p style="margin:0 0 14px;font-size:14px;line-height:1.75;'
                'color:#344054;">'
                + escape(line)
                + "</p>"
            )

    flush_bullets()
    return "\n".join(chunks)


def create_email_html(first_name="", company_name="", title="", plain_body=""):
    """Create a clean, readable HTML email without brand name or website."""
    content = _format_message(plain_body)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
</head>
<body style="margin:0;padding:24px 12px;background:#f4f6f8;font-family:Arial,Helvetica,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
    style="width:100%;border-collapse:collapse;background:#f4f6f8;">
    <tr>
      <td align="center" style="padding:0;">
        <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"
          style="width:100%;max-width:600px;background:#ffffff;border:1px solid #e7ebf0;border-radius:10px;border-collapse:separate;">
          <tr>
            <td style="padding:32px 34px 28px;">
              {content}
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
