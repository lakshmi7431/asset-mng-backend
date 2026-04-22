# services/email_service.py
# Handles SMTP connection and sends login notification emails

import smtplib
import asyncio
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

from settings.config import settings


def _build_login_email_html(user_name: str, login_time: str,
                             ip_address: str, browser: str) -> str:
    """
    Builds the HTML body for the login notification email.
    This is what the user sees in their Gmail / Outlook inbox.
    """
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head><meta charset="UTF-8"></head>
    <body style="margin:0;padding:0;background:#f4f6f9;font-family:Arial,sans-serif;">
      <table width="100%" cellpadding="0" cellspacing="0">
        <tr>
          <td align="center" style="padding:40px 20px;">
            <table width="600" cellpadding="0" cellspacing="0"
                   style="background:#fff;border-radius:10px;
                          box-shadow:0 4px 12px rgba(0,0,0,0.1);">

              <!-- Header -->
              <tr>
                <td style="background:linear-gradient(135deg,#1B3A6B,#2E6EA6);
                            padding:32px;border-radius:10px 10px 0 0;
                            text-align:center;">
                  <h1 style="color:#fff;margin:0;font-size:22px;">
                     Login Notification
                  </h1>
                  <p style="color:rgba(255,255,255,0.75);margin:8px 0 0;font-size:13px;">
                    Assets Management System
                  </p>
                </td>
              </tr>

              <!-- Green success bar -->
              <tr>
                <td style="background:#27AE60;padding:12px;text-align:center;">
                  <p style="color:#fff;margin:0;font-weight:bold;font-size:15px;">
                     You have successfully logged in
                  </p>
                </td>
              </tr>

              <!-- Body -->
              <tr>
                <td style="padding:30px 40px;">
                  <p style="color:#333;font-size:16px;margin:0 0 10px;">
                    Hello <strong>{user_name}</strong>,
                  </p>
                  <p style="color:#555;font-size:14px;line-height:1.7;margin:0 0 20px;">
                    A successful login was recorded on your account.
                    Here are the details:
                  </p>

                  <!-- Login details -->
                  <table width="100%" cellpadding="0" cellspacing="0"
                         style="background:#f8fafc;border-radius:8px;
                                border:1px solid #e2e8f0;margin-bottom:20px;">
                    <tr>
                      <td style="padding:12px 16px;color:#888;font-size:13px;
                                  border-bottom:1px solid #e2e8f0;width:35%;">
                        Date &amp; Time
                      </td>
                      <td style="padding:12px 16px;color:#222;font-weight:bold;
                                  font-size:13px;border-bottom:1px solid #e2e8f0;">
                        {login_time}
                      </td>
                    </tr>
                    <tr>
                      <td style="padding:12px 16px;color:#888;font-size:13px;
                                  border-bottom:1px solid #e2e8f0;">
                         IP Address
                      </td>
                      <td style="padding:12px 16px;color:#222;font-weight:bold;
                                  font-size:13px;border-bottom:1px solid #e2e8f0;">
                        {ip_address}
                      </td>
                    </tr>
                    <tr>
                      <td style="padding:12px 16px;color:#888;font-size:13px;">
                        💻 Browser
                      </td>
                      <td style="padding:12px 16px;color:#222;font-weight:bold;
                                  font-size:13px;">
                        {browser}
                      </td>
                    </tr>
                  </table>

                  <!-- Warning -->
                  <div style="background:#fff5f5;border-left:4px solid #e53e3e;
                               padding:14px 16px;border-radius:0 6px 6px 0;">
                    <p style="color:#c53030;font-size:13px;margin:0;line-height:1.6;">
                     <strong>Not you?</strong> If you did not perform this login,
                      please contact the administrator immediately and reset your password.
                    </p>
                  </div>
                </td>
              </tr>

              <!-- Footer -->
              <tr>
                <td style="background:#f4f6f9;padding:20px 40px;
                            border-radius:0 0 10px 10px;text-align:center;">
                  <p style="color:#aaa;font-size:12px;margin:0;">
                    This is an automated security notification from Assets Management.<br>
                    Please do not reply to this email.
                  </p>
                </td>
              </tr>

            </table>
          </td>
        </tr>
      </table>
    </body>
    </html>
    
   """

def _send_login_email_sync(to_email: str, user_name: str,
                            ip_address: str, browser: str) -> None:
  
    #print(to_email,user_name,ip_address,browser,"at send login email sync")
    login_time = datetime.now().strftime("%A, %d %B %Y — %I:%M:%S %p")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Login Successful — Assets Management"
    msg["From"]    = f"{settings.MAIL_FROM_NAME} <{settings.MAIL_FROM}>"
    msg["To"]      = to_email
    
    # Plain text fallback for clients that can't render HTML
    plain = f"""
Hello {user_name},

You have successfully logged in to Assets Management.

Date & Time : {login_time}
IP Address  : {ip_address}
Browser     : {browser}

If this was NOT you, contact the administrator immediately.

— Assets Management Security Team
    """

    msg.attach(MIMEText(plain, "plain"))
    #print("before login html")
    msg.attach(MIMEText(
        _build_login_email_html(user_name, login_time, ip_address, browser),
        "html"
    ))
    #print("after login html")
    
    server = smtplib.SMTP(settings.MAIL_SERVER, settings.MAIL_PORT)
    try:
        server.ehlo()                                   # EHLO — introduce
        server.starttls()                               # Upgrade to TLS 
        server.ehlo()                                   # EHLO again after TLS
        server.login(settings.MAIL_USERNAME,            # AUTH LOGIN
                     settings.MAIL_PASSWORD)
        server.sendmail(settings.MAIL_FROM,             # MAIL FROM + RCPT TO
                        to_email,                       # + DATA + .
                        msg.as_string())
        #print(f"[EMAIL]  Login notification sent to {to_email}")
    finally:
        server.quit()                                   # QUIT — close connection


async def send_login_notification(to_email: str, user_name: str,
                                   ip_address: str, browser: str) -> None:
    
    try:
        await asyncio.to_thread(
            _send_login_email_sync,
            to_email, user_name, ip_address, browser
        
        )
    except smtplib.SMTPAuthenticationError:
        #print(to_email,user_name,ip_address,browser,"at smtp authentication")
        #print(settings.MAIL_USERNAME,            # AUTH LOGIN
         #            settings.MAIL_PASSWORD,settings.MAIL_FROM,type(settings.MAIL_PASSWORD))
        print("[EMAIL] - Gmail authentication failed — check App Password in .env")
    except smtplib.SMTPConnectError:
        print("[EMAIL] - Cannot connect to smtp.gmail.com:587 — check internet/firewall")
    except smtplib.SMTPException as e:
        print(f"[EMAIL] - SMTP error: {e}")
    except Exception as e:
        print(f"[EMAIL] - Unexpected error: {e}")
    