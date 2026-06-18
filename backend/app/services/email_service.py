import logging
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr, formatdate
from typing import List, Optional
from datetime import date

from app.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """
    Email service for sending daily intelligence reports.
    Connects to SMTP server with SSL on port 465.
    """

    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.user = settings.SMTP_USER
        self.password = settings.SMTP_PASS
        self.max_retries = 3

    def send_daily_report(
        self,
        html_content: str,
        recipients: Optional[List[str]] = None,
        report_date: Optional[date] = None,
    ) -> bool:
        """
        Send the daily report email.

        Args:
            html_content: Rendered HTML email content.
            recipients: List of email addresses. Defaults to configured recipients.
            report_date: Date of the report for the subject line.

        Returns:
            True if sent successfully, False otherwise.
        """
        if recipients is None:
            recipients = settings.recipients_list

        if report_date is None:
            report_date = date.today()

        # Build email message
        msg = MIMEMultipart("alternative")
        msg["From"] = formataddr(("美妆行业智能日报", self.user))
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = f"【美妆日报】{report_date.strftime('%Y年%m月%d日')} 行业智能速览"
        msg["Date"] = formatdate(localtime=True)
        msg["X-Priority"] = "3"
        msg["X-Mailer"] = "Beauty Intelligence Platform"

        # Attach HTML content
        html_part = MIMEText(html_content, "html", "utf-8")
        msg.attach(html_part)

        # Also add a plain text fallback
        text_content = self._html_to_plain_text(html_content)
        text_part = MIMEText(text_content, "plain", "utf-8")
        msg.attach(text_part)

        # Send with retry
        for attempt in range(1, self.max_retries + 1):
            try:
                return self._send_smtp(msg, recipients)
            except smtplib.SMTPAuthenticationError as e:
                logger.error(f"[EmailService] SMTP authentication failed: {e}")
                return False  # Don't retry auth errors
            except smtplib.SMTPRecipientsRefused as e:
                logger.error(f"[EmailService] Recipients refused: {e}")
                return False  # Don't retry recipient errors
            except Exception as e:
                logger.warning(
                    f"[EmailService] Send attempt {attempt}/{self.max_retries} failed: {e}"
                )
                if attempt == self.max_retries:
                    logger.error(
                        f"[EmailService] Failed to send email after {self.max_retries} attempts"
                    )
                    return False

        return False

    def _send_smtp(self, msg: MIMEMultipart, recipients: List[str]) -> bool:
        """Establish SMTP SSL connection and send message."""
        # Create SSL context
        context = ssl.create_default_context()

        logger.info(f"[EmailService] Connecting to {self.host}:{self.port}...")

        # Connect with SSL (port 465)
        with smtplib.SMTP_SSL(self.host, self.port, context=context, timeout=30) as server:
            # Login
            server.login(self.user, self.password)
            logger.info("[EmailService] SMTP login successful")

            # Send
            server.sendmail(self.user, recipients, msg.as_string())
            logger.info(
                f"[EmailService] Email sent successfully to {len(recipients)} recipients"
            )

        return True

    def send_test_email(self, recipient: Optional[str] = None) -> bool:
        """
        Send a test email to verify SMTP configuration.

        Args:
            recipient: Single recipient for test. Defaults to first configured recipient.
        """
        if recipient is None:
            recipient = settings.recipients_list[0]

        test_html = """
        <html>
        <body style="font-family: -apple-system, sans-serif; padding: 40px; background: #FAF8F6;">
            <div style="max-width: 500px; margin: 0 auto; background: white; border-radius: 18px; padding: 40px; box-shadow: 0 4px 24px rgba(0,0,0,0.06);">
                <h2 style="color: #3D2C24; margin-top: 0;">✅ 邮件服务测试成功</h2>
                <p style="color: #6B5B53; line-height: 1.6;">
                    恭喜！美妆行业智能日报的邮件服务配置正确。
                </p>
                <p style="color: #6B5B53; line-height: 1.6;">
                    系统将在每天早上 8:30 自动发送行业日报到您的邮箱。
                </p>
                <hr style="border: none; border-top: 1px solid #F0EBE8; margin: 24px 0;">
                <p style="color: #9B8B83; font-size: 12px;">
                    SMTP Host: {host}<br>
                    Sender: {user}
                </p>
            </div>
        </body>
        </html>
        """.format(host=self.host, user=self.user)

        msg = MIMEMultipart("alternative")
        msg["From"] = formataddr(("美妆日报 - 测试", self.user))
        msg["To"] = recipient
        msg["Subject"] = "【测试】美妆行业智能日报 - 邮件服务配置验证"
        msg["Date"] = formatdate(localtime=True)

        html_part = MIMEText(test_html, "html", "utf-8")
        msg.attach(html_part)

        try:
            return self._send_smtp(msg, [recipient])
        except Exception as e:
            logger.error(f"[EmailService] Test email failed: {e}")
            return False

    @staticmethod
    def _html_to_plain_text(html: str) -> str:
        """Convert HTML to plain text as fallback."""
        import re
        # Remove HTML tags
        text = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL)
        text = re.sub(r"<[^>]+>", "\n", text)
        # Clean up whitespace
        text = re.sub(r"\n\s*\n", "\n\n", text)
        text = re.sub(r"[ \t]+", " ", text)
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        return "\n".join(lines[:50])  # Limit length
