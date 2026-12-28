```python
from html import escape


def _format_message(plain_body: str) -> str:
    """Convert plain-text email content into safe HTML paragraphs and lists."""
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
    first_name="",
    company_name="",
    title="",
    plain_body="",
):
    """Create a clean, minimal HTML email without brand header or website."""
    content = _format_message(plain_body)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
</head>
<body style="margin:0;padding:20px 10px;background:#f4f6f8;font-family:Arial,Helvetica,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
    <tr>
      <td align="center">
        <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"
          style="width:100%;max-width:600px;background:#ffffff;border:1px solid #e7ebf0;border-radius:10px;">
          <tr>
            <td style="padding:28px 30px;">
              {content}
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
```
