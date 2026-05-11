from rapidfuzz import fuzz

from config.filters.exclude import (
    EXCLUDE_LEVELS,
    EXCLUDE_TITLE_KEYWORDS,
    INCLUDE_LEVELS,
)   

class VacancyMatcher:
    def __init__(
        self, 
        include_keywords: list[str] | None = None,
        exclude_keywords: list[str] | None = None,
        fuzzy_threshold: int = 80,
    ) -> None:
        self.include_keywords = include_keywords or []
        self.exclude_keywords = exclude_keywords or []
        self.fuzzy_threshold = fuzzy_threshold

    def _fuzzy_contains(self, text: str, keyword: str) -> bool:
        text_lower = text.lower()
        keyword_lower = keyword.lower()

        if keyword_lower in text_lower:
            return True

        words = text_lower.split()
        for word in words:
            if fuzz.ratio(word, keyword_lower) >= self.fuzzy_threshold:
                return True

        return False

    def matches(self, title: str, description: str = "") -> bool:
        for keyword in self.exclude_keywords:
            if self._fuzzy_contains(title, keyword):
                return False

        combined_text = f"{title} {description}"
        for level in EXCLUDE_LEVELS:
            if self._fuzzy_contains(combined_text, level):
                return False

        if self.include_keywords:
            found_any = False
            for keyword in self.include_keywords:
                if self._fuzzy_contains(combined_text, keyword):
                    found_any = True
                    break
            if not found_any:
                return False

        return True    