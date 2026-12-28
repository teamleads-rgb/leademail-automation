from html import escape


def _format_message(plain_body: str) -> str:
    """Render editable plain text as safe, email-compatible HTML."""
    chunks = []
    bullets = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            items = "".join(
                '<tr><td style="padding:0 0 9px 0;color:#344054;font-size:14px;'
                'line-height:1.65;">&#8226;&nbsp; ' + item + '</td></tr>'
                for item in bullets
            )
            chunks.append(
                '<table role="presentation" width="100%" cellpadding="0" '
                'cellspacing="0" border="0" style="margin:4px 0 18px;">'
                + items + '</table>'
            )
            bullets = []

    for raw in (plain_body or "").replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not line:
            flush_bullets()
            continue
        if line.startswith(("-", "•", "–")):
            bullets.append(escape(line.lstrip("-•– ").strip()))
            continue
        flush_bullets()
        if len(line) < 70 and line.endswith(":"):
            chunks.append(
                '<h3 style="margin:22px 0 10px;color:#173b66;font-size:15px;'
                'line-height:1.4;font-weight:700;">' + escape(line[:-1]) + '</h3>'
            )
        else:
            chunks.append(
                '<p style="margin:0 0 14px;color:#475467;font-size:14px;'
                'line-height:1.75;">' + escape(line) + '</p>'
            )
    flush_bullets()
    return "\n".join(chunks)


def create_email_html(
    first_name,
    company_name,
    title="",
    plain_body="",
    brand_name="DEVENDER VERMA",
    brand_tagline="WEB DEVELOPMENT  ·  DESIGN  ·  DIGITAL SOLUTIONS",
):
    """Create a polished, responsive HTML email compatible with Gmail."""
    name = escape(str(first_name or "there").strip())
    company = escape(str(company_name or "your business").strip())
    brand = escape(str(brand_name or "YOUR COMPANY").strip())
    tagline = escape(str(brand_tagline or "").strip())
    content = _format_message(plain_body)

    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<title>{brand}</title>
</head>
<body style="margin:0;padding:0;background:#f2f5f9;font-family:Arial,Helvetica,sans-serif;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f2f5f9;">
<tr><td align="center" style="padding:34px 12px;">
<table role="presentation" width="620" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:620px;background:#ffffff;border:1px solid #e5eaf0;border-radius:16px;overflow:hidden;">
  <tr><td style="padding:0;background:#142b45;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
      <tr><td style="padding:27px 32px 25px;">
        <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
          <td valign="middle" style="width:38px;height:38px;background:#2f80ed;border-radius:10px;text-align:center;color:#ffffff;font-size:20px;font-weight:bold;">{escape(brand[:1].upper())}</td>
          <td style="padding-left:12px;">
            <p style="margin:0;color:#ffffff;font-size:19px;line-height:1.25;font-weight:700;letter-spacing:.3px;">{brand}</p>
            <p style="margin:5px 0 0;color:#b9c9da;font-size:10px;line-height:1.4;letter-spacing:1.2px;">{tagline}</p>
          </td>
        </tr></table>
      </td></tr>
    </table>
  </td></tr>
  <tr><td style="height:4px;background:#3b82f6;font-size:0;line-height:0;">&nbsp;</td></tr>
  <tr><td style="padding:34px 36px 12px;">
    <p style="margin:0 0 10px;color:#2874cf;font-size:10px;font-weight:700;letter-spacing:1.6px;text-transform:uppercase;">A BUSINESS INTRODUCTION</p>
    <h1 style="margin:0 0 22px;color:#152b45;font-size:26px;line-height:1.3;font-weight:700;">A thoughtful way to move business forward.</h1>
    <p style="margin:0 0 18px;color:#344054;font-size:14px;line-height:1.7;">Hello {name},</p>
    {content}
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:24px 0 22px;background:#f5f8fc;border:1px solid #e7edf4;border-radius:10px;">
      <tr><td style="padding:17px 19px;">
        <p style="margin:0 0 5px;color:#173b66;font-size:13px;font-weight:700;">A quick conversation?</p>
        <p style="margin:0;color:#526174;font-size:13px;line-height:1.65;">If this is relevant to {company}, simply reply to this email and we can take it from there.</p>
      </td></tr>
    </table>
    <p style="margin:0 0 4px;color:#475467;font-size:13px;line-height:1.6;">Kind regards,</p>
    <p style="margin:0;color:#172b45;font-size:14px;line-height:1.6;font-weight:700;">{brand}</p>
    <p style="margin:3px 0 20px;color:#667085;font-size:11px;line-height:1.5;">{tagline}</p>
  </td></tr>
  <tr><td style="padding:18px 36px;background:#fafbfd;border-top:1px solid #edf0f4;">
    <p style="margin:0 0 6px;color:#667085;font-size:11px;line-height:1.6;">This message is intended for the named recipient and relates to the business communication above.</p>
    <p style="margin:0;color:#8993a2;font-size:10px;line-height:1.6;">If you no longer wish to receive these messages, reply with “unsubscribe”. The sender should promptly honor the request and add your address to its suppression list.</p>
  </td></tr>
</table>
<p style="margin:14px 0 0;color:#98a2b3;font-size:10px;line-height:1.5;text-align:center;">© {brand}</p>
</td></tr>
</table>
</body>
</html>'''
