import logging
import os
from typing import Dict, Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

logger = logging.getLogger(__name__)

# Template directory path
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates")


class EmailRenderer:
    """
    Renders daily intelligence reports into HTML email format.
    Uses Jinja2 templates with inline CSS for email client compatibility.
    """

    def __init__(self):
        self.env = Environment(
            loader=FileSystemLoader(TEMPLATE_DIR),
            autoescape=select_autoescape(["html"]),
        )
        # Register custom filters
        self.env.filters["format_number"] = self._format_number
        self.env.filters["category_label"] = self._category_label
        self.env.filters["category_color"] = self._category_color
        self.env.filters["platform_label"] = self._platform_label

    def render_daily_email(self, report_data: Dict[str, Any]) -> str:
        """
        Render the daily report data into an HTML email string.

        Args:
            report_data: Structured report dict from DailyReportGenerator.

        Returns:
            Complete HTML string ready for email sending.
        """
        template = self.env.get_template("email_daily.html")

        # Prepare template context
        context = {
            "report": report_data,
            "date": report_data.get("date", ""),
            "stats": report_data.get("stats", {}),
            "featured_news": report_data.get("featured_news", []),
            "brand_spotlight": report_data.get("brand_spotlight", []),
            "social_trends": report_data.get("social_trends", []),
            "category_summary": report_data.get("category_summary", {}),
            "news_by_category": report_data.get("news_by_category", {}),
        }

        try:
            html = template.render(**context)
            logger.info(f"[EmailRenderer] Rendered email template ({len(html)} chars)")
            return html
        except Exception as e:
            logger.error(f"[EmailRenderer] Template rendering error: {e}")
            # Return a basic fallback email
            return self._render_fallback(report_data)

    def _render_fallback(self, report_data: Dict[str, Any]) -> str:
        """Render a basic fallback email if template fails."""
        date_str = report_data.get("date", "Unknown")
        stats = report_data.get("stats", {})
        featured = report_data.get("featured_news", [])

        news_html = ""
        for article in featured[:5]:
            news_html += f"""
            <tr>
                <td style="padding: 12px 0; border-bottom: 1px solid #eee;">
                    <a href="{article.get('url', '#')}" style="color: #333; text-decoration: none; font-weight: 600;">
                        {article.get('title', 'Untitled')}
                    </a>
                    <br>
                    <span style="color: #888; font-size: 12px;">{article.get('source', '')} | {article.get('category', '')}</span>
                </td>
            </tr>
            """

        return f"""
        <html>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #f5f5f5; padding: 20px;">
            <table width="600" align="center" style="background: white; border-radius: 18px; padding: 40px;">
                <tr><td>
                    <h1 style="color: #333; font-size: 24px;">美妆行业日报</h1>
                    <p style="color: #888;">{date_str}</p>
                    <p>今日收录 {stats.get('total_news', 0)} 条资讯，覆盖 {stats.get('source_count', 0)} 个来源。</p>
                    <table width="100%">
                        {news_html}
                    </table>
                </td></tr>
            </table>
        </body>
        </html>
        """

    @staticmethod
    def _format_number(value) -> str:
        """Format large numbers with K/M suffixes."""
        if not value:
            return "0"
        value = float(value)
        if value >= 1_000_000:
            return f"{value / 1_000_000:.1f}M"
        elif value >= 1_000:
            return f"{value / 1_000:.1f}K"
        return str(int(value))

    @staticmethod
    def _category_label(category: str) -> str:
        """Convert category enum to Chinese label."""
        labels = {
            "FUNDING": "融资动态",
            "POLICY": "政策法规",
            "NEW_PRODUCT": "新品发布",
            "PERSONNEL": "人事变动",
            "M_AND_A": "并购整合",
            "OTHER": "行业资讯",
        }
        return labels.get(category, "行业资讯")

    @staticmethod
    def _category_color(category: str) -> str:
        """Get accent color for each category."""
        colors = {
            "FUNDING": "#E8B4B8",
            "POLICY": "#B8C5E8",
            "NEW_PRODUCT": "#B8E8D4",
            "PERSONNEL": "#E8D4B8",
            "M_AND_A": "#D4B8E8",
            "OTHER": "#E8E4B8",
        }
        return colors.get(category, "#E8E4B8")

    @staticmethod
    def _platform_label(platform: str) -> str:
        """Convert platform enum to display name."""
        labels = {
            "WEIBO": "微博",
            "XIAOHONGSHU": "小红书",
            "DOUYIN": "抖音",
        }
        return labels.get(platform, platform)
