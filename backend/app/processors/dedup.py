import logging
from typing import List, Dict, Any, Set
from collections import defaultdict
import math

import jieba

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

logger = logging.getLogger(__name__)


class Deduplicator:
    """
    Deduplication engine using jieba word segmentation and cosine similarity.
    Removes duplicate or near-duplicate news articles based on title similarity.
    """

    def __init__(self, similarity_threshold: float = 0.75):
        """
        Initialize deduplicator.

        Args:
            similarity_threshold: Minimum cosine similarity to consider duplicates (0-1).
                                  Higher = stricter matching (fewer deduped).
        """
        self.similarity_threshold = similarity_threshold
        self._stopwords: Set[str] = self._load_stopwords()

    def _load_stopwords(self) -> Set[str]:
        """Load Chinese and English stopwords."""
        stopwords = {
            # Chinese stopwords
            "的", "了", "在", "是", "我", "有", "和", "就", "不", "人",
            "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去",
            "你", "会", "着", "没有", "看", "好", "自己", "这", "他", "她",
            "它", "那", "被", "从", "把", "让", "用", "可以", "能", "将",
            "与", "及", "或", "等", "而", "但", "如果", "因为", "所以",
            "已", "对", "为", "以", "于", "中", "来", "之",
            # English stopwords
            "the", "a", "an", "is", "are", "was", "were", "be", "been",
            "being", "have", "has", "had", "do", "does", "did", "will",
            "would", "could", "should", "may", "might", "can", "shall",
            "in", "on", "at", "to", "for", "of", "with", "by", "from",
            "and", "or", "but", "not", "no", "if", "then", "else",
            "this", "that", "these", "those", "it", "its",
        }
        return stopwords

    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize text using jieba for Chinese and simple splitting for English.
        Removes stopwords.
        """
        if not text:
            return []

        # Use jieba for segmentation (handles both Chinese and English)
        words = jieba.lcut(text)

        # Filter stopwords and short tokens
        tokens = [
            w.strip().lower()
            for w in words
            if w.strip() and len(w.strip()) > 1 and w.strip().lower() not in self._stopwords
        ]

        return tokens

    def compute_similarity(self, text1: str, text2: str) -> float:
        """
        Compute cosine similarity between two texts.
        Uses TF (term frequency) vectors.
        """
        tokens1 = self.tokenize(text1)
        tokens2 = self.tokenize(text2)

        if not tokens1 or not tokens2:
            return 0.0

        # Build vocabulary
        vocab = list(set(tokens1 + tokens2))
        vocab_index = {word: idx for idx, word in enumerate(vocab)}

        # Build TF vectors
        vec1 = np.zeros(len(vocab))
        vec2 = np.zeros(len(vocab))

        for token in tokens1:
            if token in vocab_index:
                vec1[vocab_index[token]] += 1

        for token in tokens2:
            if token in vocab_index:
                vec2[vocab_index[token]] += 1

        # Compute cosine similarity
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    def deduplicate(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate articles based on title similarity.

        Args:
            articles: List of article dictionaries with 'title' key.

        Returns:
            Deduplicated list of articles (preserves order, keeps first occurrence).
        """
        if not articles:
            return []

        unique_articles = []
        seen_titles: List[str] = []

        for article in articles:
            title = article.get("title", "")
            if not title:
                continue

            # Check against all previously seen titles
            is_duplicate = False
            for seen_title in seen_titles:
                similarity = self.compute_similarity(title, seen_title)
                if similarity >= self.similarity_threshold:
                    is_duplicate = True
                    logger.debug(
                        f"[Dedup] Duplicate found (sim={similarity:.2f}): "
                        f"'{title[:40]}...' ~ '{seen_title[:40]}...'"
                    )
                    break

            if not is_duplicate:
                unique_articles.append(article)
                seen_titles.append(title)

        removed_count = len(articles) - len(unique_articles)
        if removed_count > 0:
            logger.info(f"[Dedup] Removed {removed_count} duplicate articles")

        return unique_articles

    def deduplicate_by_url(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Quick deduplication by URL (exact match).
        Should be run before the more expensive title similarity check.
        """
        seen_urls: Set[str] = set()
        unique = []

        for article in articles:
            url = article.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique.append(article)

        removed = len(articles) - len(unique)
        if removed > 0:
            logger.info(f"[Dedup] Removed {removed} articles with duplicate URLs")

        return unique

    def full_dedup(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Full deduplication pipeline: URL dedup first, then title similarity.
        """
        # Step 1: URL-based dedup (fast)
        articles = self.deduplicate_by_url(articles)
        # Step 2: Title similarity dedup (slower but catches rephrased duplicates)
        articles = self.deduplicate(articles)
        return articles
