import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jinja2 import Template
from typing import List
from app.core.config import settings


async def send_email(
    to_email: str,
    subject: str,
    html_content: str,
    cc: List[str] = None
):
    """Send an email using SMTP."""
    message = MIMEMultipart("alternative")
    message["Subject"] = subject
    message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
    message["To"] = to_email
    
    if cc:
        message["Cc"] = ", ".join(cc)
    
    html_part = MIMEText(html_content, "html")
    message.attach(html_part)
    
    try:
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=True,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False


async def send_rfi_created_notification(
    to_email: str,
    rfi_number: str,
    subject: str,
    project_name: str,
    created_by: str,
    assigned_to: str
):
    """Send notification when RFI is created."""
    html_template = """
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>New RFI Created</h2>
            <p>A new RFI has been created and assigned to you.</p>
            <table style="border-collapse: collapse; width: 100%;">
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>RFI Number:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ rfi_number }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Subject:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ subject }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Project:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ project_name }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Created By:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ created_by }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Assigned To:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ assigned_to }}</td>
                </tr>
            </table>
            <p style="margin-top: 20px;">Please log in to the RFI Tracking System to review and respond.</p>
        </body>
    </html>
    """
    
    template = Template(html_template)
    html_content = template.render(
        rfi_number=rfi_number,
        subject=subject,
        project_name=project_name,
        created_by=created_by,
        assigned_to=assigned_to
    )
    
    email_subject = f"New RFI: {rfi_number} - {subject}"
    await send_email(to_email, email_subject, html_content)


async def send_rfi_response_notification(
    to_email: str,
    rfi_number: str,
    subject: str,
    responded_by: str,
    response_text: str
):
    """Send notification when RFI receives a response."""
    html_template = """
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>RFI Response Received</h2>
            <p>A response has been added to RFI {{ rfi_number }}.</p>
            <table style="border-collapse: collapse; width: 100%;">
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>RFI Number:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ rfi_number }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Subject:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ subject }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Responded By:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ responded_by }}</td>
                </tr>
            </table>
            <div style="margin-top: 20px; padding: 15px; background-color: #f5f5f5; border-left: 4px solid #007bff;">
                <strong>Response:</strong>
                <p>{{ response_text }}</p>
            </div>
            <p style="margin-top: 20px;">Please log in to the RFI Tracking System to view the full details.</p>
        </body>
    </html>
    """
    
    template = Template(html_template)
    html_content = template.render(
        rfi_number=rfi_number,
        subject=subject,
        responded_by=responded_by,
        response_text=response_text
    )
    
    email_subject = f"RFI Response: {rfi_number} - {subject}"
    await send_email(to_email, email_subject, html_content)


async def send_rfi_status_change_notification(
    to_email: str,
    rfi_number: str,
    subject: str,
    old_status: str,
    new_status: str,
    changed_by: str
):
    """Send notification when RFI status changes."""
    html_template = """
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>RFI Status Changed</h2>
            <p>The status of RFI {{ rfi_number }} has been updated.</p>
            <table style="border-collapse: collapse; width: 100%;">
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>RFI Number:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ rfi_number }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Subject:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ subject }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Previous Status:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ old_status }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>New Status:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ new_status }}</td>
                </tr>
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Changed By:</strong></td>
                    <td style="padding: 8px; border: 1px solid #ddd;">{{ changed_by }}</td>
                </tr>
            </table>
            <p style="margin-top: 20px;">Please log in to the RFI Tracking System to view the full details.</p>
        </body>
    </html>
    """
    
    template = Template(html_template)
    html_content = template.render(
        rfi_number=rfi_number,
        subject=subject,
        old_status=old_status,
        new_status=new_status,
        changed_by=changed_by
    )
    
    email_subject = f"RFI Status Update: {rfi_number} - {new_status.upper()}"
    await send_email(to_email, email_subject, html_content)
