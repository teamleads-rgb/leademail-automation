
from html import escape

def create_email_html(first_name, company_name, title):

    name = escape(str(first_name or "there"))
    company = escape(str(company_name or "your business"))
    role = escape(str(title or ""))

    return f"""
    <!DOCTYPE html>
    <html>
    <body style="margin:0;padding:30px 10px;background:#f3f6fb;
                 font-family:Arial,sans-serif;color:#263449;">

      <div style="max-width:620px;margin:auto;background:#ffffff;
                  border:1px solid #e5eaf1;border-radius:12px;
                  overflow:hidden;">

        <div style="background:#102a43;padding:28px 30px;">
          <h1 style="margin:0;color:#ffffff;font-size:25px;">
            REALGRENO
          </h1>
          <p style="margin:8px 0 0;color:#cbdcec;font-size:12px;">
            BUSINESS SUPPORT SERVICES
          </p>
        </div>

        <div style="padding:30px;">

          <h2 style="color:#172b4d;font-size:23px;">
            Reliable support for your growing business
          </h2>

          <p>Dear {name},</p>

          <p style="line-height:1.7;color:#526174;">
            I hope you're doing well. We provide professional business
            support services to help businesses manage their daily
            operations more efficiently.
          </p>

          <h3 style="color:#172b4d;">Our Services</h3>

          <div style="background:#f4f7fb;padding:18px;
                      border-radius:8px;margin:12px 0;">
            <h3 style="color:#2563eb;margin-top:0;">
              Bookkeeping & Accounting
            </h3>
            <p>Transaction recording, expense tracking,
            invoices and financial records.</p>
          </div>

          <div style="background:#f4f7fb;padding:18px;
                      border-radius:8px;margin:12px 0;">
            <h3 style="color:#2563eb;margin-top:0;">
              Data Entry & Management
            </h3>
            <p>Data processing, spreadsheet management
            and CRM organization.</p>
          </div>

          <div style="background:#f4f7fb;padding:18px;
                      border-radius:8px;margin:12px 0;">
            <h3 style="color:#2563eb;margin-top:0;">
              Virtual Assistant Services
            </h3>
            <p>Email management, online research
            and appointment scheduling.</p>
          </div>

          <div style="background:#f4f7fb;padding:18px;
                      border-radius:8px;margin:12px 0;">
            <h3 style="color:#2563eb;margin-top:0;">
              Administrative Support
            </h3>
            <p>Document management, reporting
            and back-office assistance.</p>
          </div>

          <p style="line-height:1.7;">
            Would you be interested in discussing whether
            these services could support {company}?
          </p>

          <p style="margin-top:28px;">
            Regards,<br>
            <strong>Operations Team</strong><br>
            REALGRENO
          </p>

        </div>

        <div style="background:#f7f9fc;padding:18px 30px;
                    border-top:1px solid #e5eaf1;
                    font-size:12px;color:#718096;">
          Business Support Services<br>
          <a href="https://www.realgreno.com/"
             style="color:#2563eb;">www.realgreno.com</a>
          <p>To stop receiving these emails, use our genuine
          unsubscribe process.</p>
        </div>

      </div>
    </body>
    </html>
    """
