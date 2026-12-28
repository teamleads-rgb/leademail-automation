from html import escape


BRAND_NAME = "REALGRENO"
BRAND_TAGLINE = "BUSINESS SUPPORT SERVICES"
WEBSITE_URL = "https://www.realgreno.com/"


def _format_message(plain_body: str) -> str:
    """Convert plain-text email content into safe, readable HTML paragraphs and lists."""
    chunks = []
    bullets = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            items = "".join(
                f'<li style="margin:0 0 7px 0;color:#344054;">{item}</li>'
                for item in bullets
            )
            chunks.append(
                '<ul style="margin:8px 0 16px 20px;padding:0;">'
                + items
                + "</ul>"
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
                '<p style="margin:18px 0 8px;font-weight:700;color:#172033;">'
                + escape(line[:-1])
                + "</p>"
            )
        else:
            chunks.append(
                '<p style="margin:0 0 13px;line-height:1.7;color:#344054;">'
                + escape(line)
                + "</p>"
            )

    flush_bullets()
    return "\n".join(chunks)


def create_email_html(
    first_name,
    company_name,
    title="",
    plain_body="",
    brand_name=None,
    brand_tagline=None,
):
    """Create a conservative, email-client-friendly HTML version of the supplied body."""
    brand = escape(str(brand_name or "REALGRENO").strip())
    tagline = escape(str(brand_tagline or "BUSINESS SUPPORT SERVICES").strip())
    content = _format_message(plain_body)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{brand}</title>
</head>
<body style="margin:0;padding:0;background:#f4f6f8;font-family:Arial,Helvetica,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#f4f6f8;padding:24px 10px;">
    <tr>
      <td align="center">
        <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;background:#ffffff;border:1px solid #e7ebf0;border-radius:10px;">
          <tr>
            <td style="padding:24px 30px;border-bottom:1px solid #edf0f3;">
              <div style="font-size:21px;line-height:1.3;font-weight:700;letter-spacing:1px;color:#172033;">{brand}</div>
              <div style="margin-top:5px;font-size:11px;letter-spacing:1.2px;color:#667085;">{tagline}</div>
            </td>
          </tr>
          <tr>
            <td style="padding:28px 30px 18px;">
              {content}
              <p style="margin:22px 0 0;font-size:13px;line-height:1.6;color:#667085;">
                If this message is not relevant to your work, you can reply and ask us not to contact you again.
                We will honor that request and exclude your address from future outreach.
              </p>
            </td>
          </tr>
          <tr>
            <td style="padding:18px 30px;background:#fafbfc;border-top:1px solid #edf0f3;">
              <div style="font-size:12px;line-height:1.6;color:#667085;">
                <strong style="color:#344054;">{brand}</strong><br>
                {tagline}<br>
                <a href="{WEBSITE_URL}" style="color:#475467;text-decoration:underline;">www.realgreno.com</a>
              </div>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
