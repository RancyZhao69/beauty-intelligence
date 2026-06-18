"""
Test email script.
Sends a test email to verify SMTP configuration.

Usage:
    python scripts/test_email.py [recipient@email.com]
"""

import sys
import os
import asyncio
from datetime import datetime, date

# Add project paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.chdir(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from dotenv import load_dotenv
load_dotenv()

from app.config import settings
from app.services.email_service import EmailService
from app.reports.email_renderer import EmailRenderer


def get_sample_report_data():
    """Generate sample report data for testing the email template."""
    today = date.today().isoformat()

    return {
        "date": today,
        "generated_at": datetime.utcnow().isoformat(),
        "stats": {
            "total_news": 24,
            "source_count": 8,
            "brands_scored": 15,
            "total_trends": 12,
            "report_date": today,
        },
        "featured_news": [
            {
                "id": 1,
                "title": "欧莱雅集团Q2财报超预期：中国市场高端美妆增长23%",
                "summary": "欧莱雅集团发布2026年第二季度财报，整体营收增长11.2%，其中中国区高端美妆线（兰蔻、YSL、赫莲娜）表现突出，同比增长23%。",
                "source": "第一财经",
                "url": "https://www.yicai.com/news/beauty",
                "image_url": None,
                "category": "FUNDING",
                "published_at": "2026-06-18T08:30:00",
                "is_featured": True,
            },
            {
                "id": 2,
                "title": "功效护肤品牌「溪木源」完成C轮融资，估值超50亿",
                "summary": "主打敏感肌修护的国货品牌溪木源宣布完成C轮融资，由红杉中国领投，老股东高瓴跟投。",
                "source": "36氪",
                "url": "https://36kr.com",
                "image_url": None,
                "category": "FUNDING",
                "published_at": "2026-06-18T07:15:00",
                "is_featured": True,
            },
            {
                "id": 3,
                "title": "NMPA发布化妆品功效宣称新规：强化临床数据要求",
                "summary": "国家药监局发布《化妆品功效宣称评价规范（2026修订版）》，要求抗皱、美白等特殊功效宣称需提供人体功效试验报告。",
                "source": "品观",
                "url": "https://www.pinguan.com",
                "image_url": None,
                "category": "POLICY",
                "published_at": "2026-06-17T16:00:00",
                "is_featured": True,
            },
            {
                "id": 4,
                "title": "Rare Beauty被LVMH以20亿美元收购",
                "summary": "LVMH集团确认以20亿美元收购Selena Gomez创立的彩妆品牌Rare Beauty，该品牌年营收超5亿美元。",
                "source": "WWD Beauty",
                "url": "https://wwd.com/beauty",
                "image_url": None,
                "category": "M_AND_A",
                "published_at": "2026-06-17T22:00:00",
                "is_featured": True,
            },
            {
                "id": 5,
                "title": "珀莱雅上半年营收突破60亿，抖音渠道占比首超天猫",
                "summary": "珀莱雅发布中期业绩预告，上半年营收预计60-63亿元，同比增长35%。抖音电商渠道贡献超40%营收。",
                "source": "CBO化妆品财经在线",
                "url": "https://www.cbo.cn",
                "image_url": None,
                "category": "NEW_PRODUCT",
                "published_at": "2026-06-18T09:00:00",
                "is_featured": True,
            },
        ],
        "brand_spotlight": [
            {
                "rank": 1,
                "brand": {
                    "id": 1,
                    "name": "可复美",
                    "name_en": "COMFY",
                    "category": "功效护肤",
                    "description": "巨子生物旗下重组胶原蛋白护肤品牌",
                },
                "score": {
                    "total_score": 92.5,
                    "social_growth_rate": 88.0,
                    "sales_growth_rate": 95.0,
                    "search_trend_score": 90.0,
                    "funding_signal": 80.0,
                    "new_product_activity": 85.0,
                    "analysis_text": "可复美依托重组胶原蛋白技术壁垒，社交媒体热度大幅增长。抖音渠道GMV同比增长180%，品牌心智占有率提升明显。",
                },
            },
            {
                "rank": 2,
                "brand": {
                    "id": 2,
                    "name": "谷雨",
                    "name_en": "GUYU",
                    "category": "天然护肤",
                    "description": "以光甘草定美白切入功效护肤赛道",
                },
                "score": {
                    "total_score": 88.3,
                    "social_growth_rate": 82.0,
                    "sales_growth_rate": 90.0,
                    "search_trend_score": 85.0,
                    "funding_signal": 75.0,
                    "new_product_activity": 80.0,
                    "analysis_text": "谷雨品牌搜索热度持续攀升，消费者主动搜索意愿增强。完成B轮融资后加速产品线扩张，从美白延伸至抗老赛道。",
                },
            },
            {
                "rank": 3,
                "brand": {
                    "id": 3,
                    "name": "观夏",
                    "name_en": "To Summer",
                    "category": "东方香氛",
                    "description": "东方香氛生活品牌",
                },
                "score": {
                    "total_score": 85.1,
                    "social_growth_rate": 90.0,
                    "sales_growth_rate": 78.0,
                    "search_trend_score": 88.0,
                    "funding_signal": 70.0,
                    "new_product_activity": 82.0,
                    "analysis_text": "观夏在多个维度均表现出色，社交声量、产品力和市场表现协同增长，综合竞争力突出。",
                },
            },
        ],
        "social_trends": [
            {"platform": "WEIBO", "topic": "早C晚A护肤法", "heat_value": 23000000, "category": "skincare", "rank": 1},
            {"platform": "XIAOHONGSHU", "topic": "夏日清透妆容", "heat_value": 12000000, "category": "makeup", "rank": 2},
            {"platform": "WEIBO", "topic": "国货美妆出海", "heat_value": 18000000, "category": "brand", "rank": 3},
            {"platform": "DOUYIN", "topic": "防晒霜实测", "heat_value": 52000000, "category": "skincare", "rank": 4},
            {"platform": "XIAOHONGSHU", "topic": "敏感肌屏障修护", "heat_value": 9500000, "category": "skincare", "rank": 5},
            {"platform": "DOUYIN", "topic": "素颜霜测评", "heat_value": 38000000, "category": "makeup", "rank": 6},
            {"platform": "WEIBO", "topic": "胶原蛋白护肤", "heat_value": 7200000, "category": "skincare", "rank": 7},
            {"platform": "XIAOHONGSHU", "topic": "纯净美妆", "heat_value": 8200000, "category": "general", "rank": 8},
        ],
        "category_summary": {
            "FUNDING": 5,
            "NEW_PRODUCT": 8,
            "POLICY": 3,
            "M_AND_A": 2,
            "PERSONNEL": 1,
            "OTHER": 5,
        },
        "news_by_category": {},
    }


def main():
    """Run the test email."""
    print("=" * 50)
    print("Beauty Intelligence Platform - Email Test")
    print("=" * 50)

    # Configuration check
    print(f"\n  SMTP Host:  {settings.SMTP_HOST}")
    print(f"  SMTP Port:  {settings.SMTP_PORT}")
    print(f"  SMTP User:  {settings.SMTP_USER}")
    print(f"  SMTP Pass:  {'*' * min(len(settings.SMTP_PASS), 8) if settings.SMTP_PASS else '(not set)'}")
    print(f"  Recipients: {settings.recipients_list}")

    # Generate sample report and render email
    print("\n[1/3] Generating sample report data...")
    report_data = get_sample_report_data()
    print(f"      News: {len(report_data['featured_news'])} featured")
    print(f"      Brands: {len(report_data['brand_spotlight'])} spotlight")
    print(f"      Trends: {len(report_data['social_trends'])} items")

    print("\n[2/3] Rendering HTML email template...")
    renderer = EmailRenderer()
    html_content = renderer.render_daily_email(report_data)
    print(f"      Rendered: {len(html_content)} chars ({len(html_content) / 1024:.1f} KB)")

    # Save preview
    preview_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
    os.makedirs(preview_dir, exist_ok=True)
    preview_path = os.path.join(preview_dir, 'email_preview.html')
    with open(preview_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"      Preview saved: {os.path.abspath(preview_path)}")

    # Check if SMTP is configured
    if not settings.SMTP_USER or not settings.SMTP_PASS:
        print("\n[3/3] SMTP credentials not configured - skipping send.")
        print("      Set SMTP_USER and SMTP_PASS in backend/.env to send emails.")
        print(f"\n      Open the preview file in a browser to see the rendered email.")
        return

    # Send test
    print("\n[3/3] Sending test email...")
    recipient = sys.argv[1] if len(sys.argv) > 1 else settings.recipients_list[0]
    print(f"      To: {recipient}")

    email_service = EmailService()

    # Try sending the full rendered report
    success = email_service.send_daily_report(
        html_content=html_content,
        recipients=[recipient],
        report_date=date.today(),
    )

    if success:
        print(f"\n      SUCCESS! Email sent to {recipient}")
        print(f"      Check your inbox.")
    else:
        print(f"\n      FAILED! Could not send email.")
        print("      Check SMTP credentials and network connectivity.")
        print(f"\n      But you can still view the rendered email at:")
        print(f"      {os.path.abspath(preview_path)}")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()
