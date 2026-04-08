# scripts/email_report.py
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
from datetime import datetime


def send_report(output_path: str, recipient_email: str):
    """
    Sends the generated Excel report as an email attachment.

    Args:
        output_path:      Full path to the .xlsx file to attach
        recipient_email:  Email address to send the report to
    """

    # --- Pull credentials from environment variables ---
    # Never hardcode passwords in code — set these in your terminal once:
    #   Windows:
    #     setx EMAIL_USER "youraddress@gmail.com"
    #     setx EMAIL_PASSWORD "your-app-password"
    sender_email    = os.environ.get('EMAIL_USER')
    sender_password = os.environ.get('EMAIL_PASSWORD')

    if not sender_email or not sender_password:
        print("ERROR: EMAIL_USER and EMAIL_PASSWORD environment variables not set.")
        print("See setup instructions below this script.")
        return

    # --- Build the email ---
    msg = MIMEMultipart()
    msg['From']    = sender_email
    msg['To']      = recipient_email
    msg['Subject'] = f"FY2026 Federal Contract Portfolio Report — {datetime.now().strftime('%B %d, %Y')}"

    body = f"""
Hello,

Please find attached the automated FY2026 Federal Contract Portfolio Report,
generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}.

This report includes:
  - Executive Summary with key portfolio metrics
  - At-Risk Contracts (expiring within 30 and 90 days)
  - Top 25 Agencies by Obligated Value
  - Top 50 Contractors by Total Award Value
  - Contract Distribution by State
  - Top 30 Industries by Obligated Value

This report was generated automatically by the Benson Analytics
Contract Reporting Pipeline. No manual data entry was required.

—
Benson Analytics
Automated Reporting System
    """

    msg.attach(MIMEText(body, 'plain'))

    # --- Attach the Excel file ---
    if not os.path.exists(output_path):
        print(f"ERROR: Report file not found at {output_path}")
        return

    with open(output_path, 'rb') as f:
        attachment = MIMEBase('application', 'octet-stream')
        attachment.set_payload(f.read())
        encoders.encode_base64(attachment)
        attachment.add_header(
            'Content-Disposition',
            f'attachment; filename="{os.path.basename(output_path)}"'
        )
        msg.attach(attachment)

    # --- Send via Gmail SMTP ---
    try:
        print(f"Sending report to {recipient_email}...")
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print("Report emailed successfully.")
    except smtplib.SMTPAuthenticationError:
        print("ERROR: Authentication failed. Check your EMAIL_USER and EMAIL_PASSWORD.")
        print("Make sure you are using a Gmail App Password, not your regular password.")
    except smtplib.SMTPException as e:
        print(f"ERROR: Failed to send email — {e}")


if __name__ == '__main__':
    # --- Test it directly by running: python scripts/email_report.py ---
    import glob

    # Find the most recently generated report in the output folder
    reports = glob.glob('output/*.xlsx')
    if not reports:
        print("No report found in output/ folder. Run main.py first.")
    else:
        latest_report = max(reports, key=os.path.getctime)
        print(f"Found report: {latest_report}")

        # Change this to whatever email you want to send to
        TEST_RECIPIENT = "your@email.com"
        send_report(latest_report, TEST_RECIPIENT)