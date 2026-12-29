from html import escape
import re


SECTION_LABELS = {
    "OUR SERVICES",
    "BOOKKEEPING & ACCOUNTING",
    "DATA ENTRY & MANAGEMENT",
    "VIRTUAL ASSISTANCE",
    "ADMINISTRATIVE SUPPORT",
}


def _format_message(plain_body: str) -> str:
    """Render plain text as a polished, email-client-friendly business email."""
    lines = (plain_body or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    chunks = []
    bullets = []
    paragraph_lines = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            li_html = "".join(
                '<tr><td width="20" valign="top" style="padding:0 0 9px 0;'
                'font-size:14px;line-height:1.6;color:#2563eb;">&#8226;</td>'
                '<td style="padding:0 0 9px 0;font-size:14px;line-height:1.65;'
                'color:#344054;">' + item + '</td></tr>'
                for item in bullets
            )
            chunks.append(
                '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
                'border="0" style="border-collapse:collapse;margin:4px 0 13px 0;">'
                + li_html + '</table>'
            )
            bullets = []

    def flush_paragraph():
        nonlocal paragraph_lines
        if paragraph_lines:
            paragraph = " ".join(paragraph_lines)
            chunks.append(
                '<p style="margin:0 0 16px 0;font-family:Arial,Helvetica,sans-serif;'
                'font-size:14px;line-height:1.75;color:#475467;">'
                + escape(paragraph) + '</p>'
            )
            paragraph_lines = []

    for raw in lines:
        line = raw.strip()

        if not line:
            flush_paragraph()
            flush_bullets()
            continue

        if line.startswith(("-", "•", "–")):
            flush_paragraph()
            bullets.append(escape(line.lstrip("-•– ").strip()))
            continue

        if line.upper() in SECTION_LABELS:
            flush_paragraph()
            flush_bullets()
            if line.upper() == "OUR SERVICES":
                chunks.append(
                    '<p style="margin:26px 0 12px 0;font-family:Arial,Helvetica,sans-serif;'
                    'font-size:11px;line-height:1.4;font-weight:700;letter-spacing:1.5px;'
                    'color:#2563eb;">OUR SERVICES</p>'
                )
            else:
                chunks.append(
                    '<p style="margin:19px 0 9px 0;padding-bottom:8px;'
                    'border-bottom:1px solid #e9eef5;font-family:Arial,Helvetica,sans-serif;'
                    'font-size:13px;line-height:1.5;font-weight:700;letter-spacing:.35px;'
                    'color:#1d2939;">' + escape(line.upper()) + '</p>'
                )
            continue

        flush_bullets()

        # Keep greeting and sign-off on distinct lines with a little more emphasis.
        if line.lower().startswith(("hello ", "hi ", "dear ")):
            flush_paragraph()
            chunks.append(
                '<p style="margin:0 0 17px 0;font-family:Arial,Helvetica,sans-serif;'
                'font-size:16px;line-height:1.5;font-weight:700;color:#101828;">'
                + escape(line) + '</p>'
            )
        elif line.lower() in ("best regards,", "kind regards,", "regards,"):
            flush_paragraph()
            chunks.append(
                '<p style="margin:22px 0 5px 0;font-family:Arial,Helvetica,sans-serif;'
                'font-size:14px;line-height:1.6;color:#475467;">'
                + escape(line) + '</p>'
            )
        elif line == "Devender":
            flush_paragraph()
            chunks.append(
                '<p style="margin:0 0 3px 0;font-family:Arial,Helvetica,sans-serif;'
                'font-size:14px;line-height:1.5;font-weight:700;color:#101828;">Devender</p>'
            )
        elif line == "Business Support Services":
            flush_paragraph()
            chunks.append(
                '<p style="margin:0;font-family:Arial,Helvetica,sans-serif;'
                'font-size:12px;line-height:1.5;color:#667085;">'
                'Business Support Services</p>'
            )
        else:
            paragraph_lines.append(line)

    flush_paragraph()
    flush_bullets()
    return "\n".join(chunks)


def create_email_html(first_name="", company_name="", title="", plain_body=""):
    """Create a polished responsive email without company logo or website."""
    content = _format_message(plain_body)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <title>Business Support Services</title>
</head>
<body style="margin:0;padding:0;background-color:#f2f4f7;font-family:Arial,Helvetica,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
    bgcolor="#f2f4f7" style="width:100%;border-collapse:collapse;background-color:#f2f4f7;">
    <tr>
      <td align="center" style="padding:34px 14px;">
        <table role="presentation" width="620" cellpadding="0" cellspacing="0" border="0"
          style="width:100%;max-width:620px;border-collapse:separate;background:#ffffff;
          border:1px solid #e4e7ec;border-radius:12px;overflow:hidden;">
          <tr>
            <td height="5" bgcolor="#2563eb"
              style="height:5px;line-height:5px;font-size:0;background:#2563eb;">&nbsp;</td>
          </tr>
          <tr>
            <td style="padding:30px 36px 32px 36px;">
              {content}
            </td>
          </tr>
        </table>
        <table role="presentation" width="620" cellpadding="0" cellspacing="0" border="0"
          style="width:100%;max-width:620px;border-collapse:collapse;">
          <tr>
            <td align="center" style="padding:15px 12px 0 12px;font-family:Arial,Helvetica,sans-serif;
              font-size:11px;line-height:1.5;color:#98a2b3;">
              You are receiving this message because your business contact details were available to us.
              If you do not wish to receive further messages, reply and let us know.
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
