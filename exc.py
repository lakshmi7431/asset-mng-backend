"""
Email service for sending welcome emails with credentials.
Minimal implementation - only sends welcome emails as per requirements.
"""
import asyncio
from typing import Dict, Any, Optional
from pathlib import Path
import aiosmtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from jinja2 import Template
import logging

from app.core.config import settings

logger = logging.getLogger(_name_)


class EmailService:
    """Email service for sending credentials and notifications."""
    
    def _init_(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.email_from = settings.EMAIL_FROM
        self.email_from_name = settings.EMAIL_FROM_NAME
        
        # Email templates
        self.templates = {
            "welcome": self._get_welcome_template(),
        }
        
    def _get_welcome_template(self) -> Template:
        """Get the welcome email template."""
        template_content = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            background-color: #4F46E5;
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 5px 5px 0 0;
        }
        .content {
            background-color: #f9f9f9;
            padding: 30px;
            border-radius: 0 0 5px 5px;
            border: 1px solid #e0e0e0;
            border-top: none;
        }
        .credentials {
            background-color: #fff;
            border: 2px dashed #4F46E5;
            padding: 20px;
            margin: 20px 0;
            border-radius: 5px;
        }
        .credentials-item {
            margin: 10px 0;
            padding: 10px;
            background-color: #f0f9ff;
            border-radius: 3px;
        }
        .footer {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e0e0e0;
            font-size: 12px;
            color: #666;
            text-align: center;
        }
        .warning {
            background-color: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .button {
            display: inline-block;
            padding: 12px 24px;
            background-color: #4F46E5;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Welcome to {{ project_name }}!</h1>
    </div>
    
    <div class="content">
        <p>Hello {{ full_name }},</p>
        
        <p>Your account has been created in the {{ project_name }} system. Here are your login credentials:</p>
        
        <div class="credentials">
            <div class="credentials-item">
                <strong>Login URL:</strong> {{ login_url }}
            </div>
            <div class="credentials-item">
                <strong>Username:</strong> {{ username }}
            </div>
            <div class="credentials-item">
                <strong>Temporary Password:</strong> {{ password }}
            </div>
            <div class="credentials-item">
                <strong>Role:</strong> {{ role }}
            </div>
        </div>
        
        <div class="warning">
            <strong>Important:</strong> For security reasons, you must change your password on first login.
            This temporary password will expire in 24 hours.
        </div>
        
        <p>
            <a href="{{ login_url }}" class="button">Login to {{ project_name }}</a>
        </p>
        
        <p>If you have any questions, please contact your manager or system administrator.</p>
        
        <div class="footer">
            <p>This is an automated message from {{ project_name }}. Please do not reply to this email.</p>
            <p>If you did not expect this email, please contact your system administrator immediately.</p>
        </div>
    </div>
</body>
</html>
"""
        return Template(template_content)
    
    async def _send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """Send an email using SMTP."""
        if not text_content:
            # Create plain text version from HTML
            import re
            text_content = re.sub(r'<[^>]+>', '', html_content)
            text_content = re.sub(r'\n\s*\n', '\n\n', text_content).strip()
        
        try:
            message = MIMEMultipart("alternative")
            message["From"] = f"{self.email_from_name} <{self.email_from}>"
            message["To"] = to_email
            message["Subject"] = subject
            
            # Add plain text and HTML versions
            message.attach(MIMEText(text_content, "plain"))
            message.attach(MIMEText(html_content, "html"))
            
            # Send email
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                use_tls=(self.smtp_port == 465),  # SSL/TLS
                start_tls=(self.smtp_port == 587),  # STARTTLS
            )
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            # For development, print the email content instead of failing
            if settings.DEBUG:
                print(f"\n{'='*60}")
                print(f"DEBUG MODE: Would send email to {to_email}")
                print(f"Subject: {subject}")
                print(f"Content preview: {text_content[:200]}...")
                print(f"{'='*60}\n")
            return False
    
    async def send_welcome_email(
        self,
        to_email: str,
        full_name: str,
        username: str,
        password: str,
        role: str
    ) -> bool:
        """
        Send welcome email with credentials to new employee.
        
        Args:
            to_email: Employee's personal email
            full_name: Employee's full name
            username: Generated username
            password: Generated temporary password
            role: User role (employee/manager/admin)
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        subject = f"Welcome to {settings.PROJECT_NAME} - Your Login Credentials"
        
        # Prepare template data
        template_data = {
            "project_name": settings.PROJECT_NAME,
            "full_name": full_name,
            "username": username,
            "password": password,
            "role": role.title().replace("_", " "),
            "login_url": f"{settings.SERVER_HOST}/login"
        }
        
        # Render HTML content
        html_content = self.templates["welcome"].render(**template_data)
        
        # Send email
        success = await self._send_email(
            to_email=to_email,
            subject=subject,
            html_content=html_content
        )
        
        return success
    
    async def test_connection(self) -> bool:
        """Test SMTP connection."""
        try:
            # Test connection
            smtp = aiosmtplib.SMTP(
                hostname=self.smtp_host,
                port=self.smtp_port,
                use_tls=(self.smtp_port == 465),
            )
            
            await smtp.connect()
            
            # Try STARTTLS for port 587
            if self.smtp_port == 587:
                await smtp.starttls()
            
            # Try to login
            if self.smtp_user and self.smtp_password:
                await smtp.login(self.smtp_user, self.smtp_password)
            
            await smtp.quit()
            
            logger.info("SMTP connection test successful")
            return True
            
        except Exception as e:
            logger.error(f"SMTP connection test failed: {e}")
            if settings.DEBUG:
                print(f"\nDEBUG: SMTP connection would fail: {e}")
                print(f"Host: {self.smtp_host}:{self.smtp_port}")
                print(f"User: {self.smtp_user}")
                print("In DEBUG mode, emails will be printed to console instead.\n")
            return False


# Global email service instance
email_service = EmailService()


async def send_welcome_email_async(
    to_email: str,
    full_name: str,
    username: str,
    password: str,
    role: str
) -> bool:
    """Async wrapper for sending welcome email."""
    return await email_service.send_welcome_email(
        to_email=to_email,
        full_name=full_name,
        username=username,
        password=password,
        role=role
    )


def send_welcome_email_sync(
    to_email: str,
    full_name: str,
    username: str,
    password: str,
    role: str
) -> bool:
    """Synchronous wrapper for sending welcome email."""
    try:
        return asyncio.run(send_welcome_email_async(
            to_email=to_email,
            full_name=full_name,
            username=username,
            password=password,
            role=role
        ))
    except Exception as e:
        logger.error(f"Failed to send welcome email synchronously: {e}")
        return False