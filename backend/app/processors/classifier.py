import logging
import re
from typing import List, Dict, Any

from app.models.news import NewsCategory

logger = logging.getLogger(__name__)


# Keyword mappings for classification
CATEGORY_KEYWORDS = {
    NewsCategory.FUNDING: {
        "en": [
            "funding", "raised", "investment", "series a", "series b", "series c",
            "seed round", "venture capital", "vc", "valuation", "ipo", "fundraise",
            "capital", "investor", "backed", "million", "billion", "round",
            "financing", "pre-ipo", "angel investor",
        ],
        "zh": [
            "融资", "投资", "估值", "A轮", "B轮", "C轮", "天使轮",
            "风投", "资本", "IPO", "上市", "募资", "获投",
            "战略投资", "股权", "基金", "融资额", "领投", "跟投",
        ],
    },
    NewsCategory.POLICY: {
        "en": [
            "regulation", "policy", "fda", "compliance", "ban", "law",
            "legislation", "regulatory", "approved", "standard", "guideline",
            "inspection", "recall", "safety", "label", "ingredient ban",
        ],
        "zh": [
            "政策", "法规", "监管", "药监局", "备案", "合规",
            "标准", "禁令", "审批", "检查", "召回", "新规",
            "条例", "管理办法", "整改", "处罚", "规范",
        ],
    },
    NewsCategory.NEW_PRODUCT: {
        "en": [
            "launch", "new product", "release", "debut", "collection",
            "formula", "innovation", "unveil", "introduce", "limited edition",
            "skincare line", "new shade", "reformulated", "patent",
        ],
        "zh": [
            "新品", "上市", "发布", "首发", "限定", "新款",
            "创新", "配方", "升级", "联名", "系列", "推出",
            "面世", "亮相", "专利", "研发", "上新",
        ],
    },
    NewsCategory.PERSONNEL: {
        "en": [
            "ceo", "cto", "cfo", "appointed", "resigned", "hire",
            "executive", "leadership", "president", "director", "board",
            "management", "founder", "co-founder", "steps down", "joins",
        ],
        "zh": [
            "任命", "离职", "加入", "高管", "总裁", "总经理",
            "董事", "创始人", "换帅", "上任", "卸任", "人事",
            "管理层", "CEO", "职位", "团队",
        ],
    },
    NewsCategory.M_AND_A: {
        "en": [
            "acquisition", "merge", "acquire", "buyout", "takeover",
            "deal", "purchase", "divest", "spin-off", "joint venture",
            "partnership", "stake", "subsidiary", "consolidation",
        ],
        "zh": [
            "收购", "并购", "合并", "出售", "剥离", "合资",
            "股权转让", "控股", "子公司", "战略合作",
            "重组", "入股", "接手", "整合",
        ],
    },
}

# Weights for different text fields
FIELD_WEIGHTS = {
    "title": 3.0,  # Title matches are most important
    "summary": 1.5,
}


class NewsClassifier:
    """
    Classifies news articles into categories based on keyword matching.
    Uses weighted scoring across title and summary fields.
    """

    def __init__(self):
        self._compiled_patterns = self._compile_patterns()

    def _compile_patterns(self) -> Dict[NewsCategory, Dict[str, List[re.Pattern]]]:
        """Pre-compile regex patterns for faster matching."""
        compiled = {}
        for category, lang_keywords in CATEGORY_KEYWORDS.items():
            compiled[category] = {}
            for lang, keywords in lang_keywords.items():
                patterns = []
                for kw in keywords:
                    # Create case-insensitive pattern with word boundaries for English
                    if lang == "en":
                        pattern = re.compile(r"\b" + re.escape(kw) + r"\b", re.IGNORECASE)
                    else:
                        # Chinese doesn't use word boundaries
                        pattern = re.compile(re.escape(kw), re.IGNORECASE)
                    patterns.append(pattern)
                compiled[category][lang] = patterns
        return compiled

    def classify(self, article: Dict[str, Any]) -> NewsCategory:
        """
        Classify a single article into a category.

        Args:
            article: Dict with 'title' and optionally 'summary' keys.

        Returns:
            The most likely NewsCategory.
        """
        title = article.get("title", "")
        summary = article.get("summary", "") or ""

        # Score each category
        scores: Dict[NewsCategory, float] = {}

        for category, lang_patterns in self._compiled_patterns.items():
            score = 0.0

            for lang, patterns in lang_patterns.items():
                for pattern in patterns:
                    # Check title (higher weight)
                    if pattern.search(title):
                        score += FIELD_WEIGHTS["title"]
                    # Check summary
                    if pattern.search(summary):
                        score += FIELD_WEIGHTS["summary"]

            scores[category] = score

        # Find highest scoring category
        if not scores or max(scores.values()) == 0:
            return NewsCategory.OTHER

        best_category = max(scores, key=scores.get)

        # Require minimum score to avoid false positives
        if scores[best_category] < 3.0:
            return NewsCategory.OTHER

        return best_category

    def classify_batch(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Classify a batch of articles, updating their category field.

        Args:
            articles: List of article dicts.

        Returns:
            Same list with 'category' field updated.
        """
        category_counts: Dict[str, int] = {}

        for article in articles:
            category = self.classify(article)
            article["category"] = category

            cat_name = category.value
            category_counts[cat_name] = category_counts.get(cat_name, 0) + 1

        logger.info(f"[Classifier] Classification results: {category_counts}")
        return articles

    def get_featured_articles(
        self, articles: List[Dict[str, Any]], max_featured: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Select featured articles based on category importance.
        Prioritizes: FUNDING > M_AND_A > NEW_PRODUCT > PERSONNEL > POLICY > OTHER
        """
        priority_order = [
            NewsCategory.FUNDING,
            NewsCategory.M_AND_A,
            NewsCategory.NEW_PRODUCT,
            NewsCategory.PERSONNEL,
            NewsCategory.POLICY,
            NewsCategory.OTHER,
        ]

        featured = []
        for category in priority_order:
            if len(featured) >= max_featured:
                break
            category_articles = [
                a for a in articles
                if a.get("category") == category and a not in featured
            ]
            # Take up to 2 from each category
            for article in category_articles[:2]:
                if len(featured) >= max_featured:
                    break
                article["is_featured"] = True
                featured.append(article)

        return featured
