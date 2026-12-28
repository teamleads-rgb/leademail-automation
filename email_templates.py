from html import escape


def _format_message(plain_body: str) -> str:
    """Convert editable plain-text content into safe, email-friendly HTML."""
    lines = (plain_body or "").replace("\r\n", "\n").split("\n")
    parts = []
    bullets = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            items = "".join(
                f'<li style="margin:0 0 8px;color:#344256;line-height:1.6;">{item}</li>'
                for item in bullets
            )
            parts.append(
                '<ul style="margin:8px 0 20px;padding-left:22px;">'
                + items + '</ul>'
            )
            bullets = []

    for raw in lines:
        line = raw.strip()
        if not line:
            flush_bullets()
            continue
        if line.startswith(("-", "•", "–")):
            bullets.append(escape(line.lstrip("-•– ").strip()))
            continue
        flush_bullets()
        if len(line) < 65 and line.endswith(":"):
            parts.append(
                f'<h3 style="margin:22px 0 10px;color:#17365d;font-size:16px;">{escape(line[:-1])}</h3>'
            )
        else:
            parts.append(
                f'<p style="margin:0 0 15px;color:#3f4d60;font-size:14px;line-height:1.75;">{escape(line)}</p>'
            )
    flush_bullets()
    return "\n".join(parts)


def create_email_html(
    first_name,
    company_name,
    title="",
    plain_body="",
    brand_name="DEVENDER VERMA",
    brand_tagline="DIGITAL & BUSINESS SERVICES",
):
    """Build a polished responsive HTML email around the user's editable copy."""
    name = escape(str(first_name or "there").strip())
    company = escape(str(company_name or "your business").strip())
    brand = escape(str(brand_name or "YOUR COMPANY").strip())
    tagline = escape(str(brand_tagline or "").strip())
    message_html = _format_message(plain_body)

    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="x-apple-disable-message-reformatting">
  <title>{brand}</title>
</head>
<body style="margin:0;padding:0;background-color:#eef2f7;font-family:Arial,Helvetica,sans-serif;color:#243247;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#eef2f7;border-collapse:collapse;">
    <tr><td align="center" style="padding:32px 12px;">
      <table role="presentation" width="620" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:620px;background:#ffffff;border:1px solid #e3e9f1;border-radius:14px;overflow:hidden;">
        <tr><td style="padding:25px 30px;background:#10243a;">
          <p style="margin:0;color:#ffffff;font-size:21px;line-height:1.3;font-weight:700;letter-spacing:1.1px;">{brand}</p>
          <p style="margin:6px 0 0;color:#a9c2dc;font-size:10px;letter-spacing:2px;">{tagline}</p>
        </td></tr>
        <tr><td height="4" style="height:4px;background:#2f80ed;font-size:0;line-height:0;">&nbsp;</td></tr>
        <tr><td style="padding:32px 34px 20px;">
          <p style="margin:0 0 9px;color:#2f80ed;font-size:11px;font-weight:700;letter-spacing:1.5px;">A NOTE FOR {escape(company.upper())}</p>
          <h1 style="margin:0 0 22px;color:#172b45;font-size:25px;line-height:1.3;font-weight:700;">A more effective way to support your business</h1>
          <p style="margin:0 0 19px;color:#344256;font-size:14px;line-height:1.65;">Hello {name},</p>
          {message_html}
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:24px 0 10px;background:#f4f8fd;border-left:3px solid #2f80ed;">
            <tr><td style="padding:15px 17px;"><p style="margin:0;color:#344256;font-size:13px;line-height:1.65;">If this is relevant to your current business needs, you can reply to this email to continue the conversation.</p></td></tr>
          </table>
          <p style="margin:25px 0 5px;color:#344256;font-size:14px;line-height:1.6;">Regards,</p>
          <p style="margin:0;color:#172b45;font-size:14px;line-height:1.6;font-weight:700;">{brand}</p>
          <p style="margin:3px 0 0;color:#718096;font-size:12px;line-height:1.5;">{tagline}</p>
        </td></tr>
        <tr><td style="padding:19px 34px;background:#f7f9fc;border-top:1px solid #e8edf3;">
          <p style="margin:0 0 7px;color:#526174;font-size:11px;line-height:1.6;">This message is intended for the named recipient and relates to the business communication described above.</p>
          <p style="margin:0;color:#7b8797;font-size:10px;line-height:1.6;">If you no longer wish to receive these messages, reply with “unsubscribe” and the sender should add your address to its suppression list.</p>
        </td></tr>
      </table>
      <p style="margin:14px 0 0;color:#8a96a6;font-size:10px;line-height:1.5;text-align:center;">© {brand}</p>
    </td></tr>
  </table>
</body>
</html>'''
