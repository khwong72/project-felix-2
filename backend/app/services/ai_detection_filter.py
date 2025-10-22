"""
AI Writing Detection and Filter Service.

Detects and removes common AI-generated writing patterns to make content
sound more human, original, and authentic.
"""

import re
from typing import Dict, Tuple, List
from app.core.logging import logger


class AIDetectionFilter:
    """Detects and filters AI-like writing patterns."""

    # Grandiose language patterns
    GRANDIOSE_PATTERNS = [
        r"serves as a testament to",
        r"plays a vital role",
        r"is deeply rooted in",
        r"stands as a beacon",
        r"testament to the power",
        r"epitomizes the essence",
        r"embodies the very spirit",
        r"stands at the forefront",
        r"represents a paradigm shift",
    ]

    # Bland analysis patterns (inanimate -ing constructions)
    BLAND_ANALYSIS_PATTERNS = [
        r"\b(highlighting|ensuring|emphasizing|demonstrating|underscoring|illustrating|showcasing|exemplifying)\s+(?:that|how|why)",
        r"\b(revealing|indicating|suggesting)\s+(?:that|why|how)",
    ]

    # Promotional/positively-loaded language
    PROMOTIONAL_WORDS = [
        "vibrant", "rich tapestry", "groundbreaking", "transformative",
        "innovative edge", "cutting-edge", "revolutionary", "unprecedented",
        "paradigm-shifting", "game-changing", "remarkable", "extraordinary",
        "compelling", "remarkable insight", "fascinating perspective"
    ]

    # Didactic disclaimers
    DIDACTIC_PATTERNS = [
        r"It\'s important to note that",
        r"Crucially,",
        r"It should be emphasized that",
        r"One cannot overstate",
        r"It cannot be overstated that",
        r"Worth noting is",
        r"To be clear,",
    ]

    # Vague attributions
    VAGUE_ATTRIBUTION_PATTERNS = [
        r"Observers have argued",
        r"Some critics say",
        r"Many believe",
        r"It is widely believed",
        r"Experts agree",
        r"It is commonly understood",
        r"As many know",
    ]

    # Negative parallelisms & "No ..., no ..., just ..." constructions
    # Fixed to avoid ReDoS with non-greedy matching and limited character classes
    NEGATIVE_PARALLELISM_PATTERNS = [
        r"No\s+[^.]{1,50}\.\s*No\s+[^.]{1,50}\.\s*Just\s+",
        r"Not only does.{1,100}?but it also",
    ]

    # Rule of three patterns (to detect overuse)
    RULE_OF_THREE_PATTERN = r"\b\w+,\s+\w+,\s+(?:and\s+)?\w+\b"

    # Formatting issues
    EXCESSIVE_EMDASH_PATTERN = r"—"
    EXCESSIVE_BOLD_PATTERN = r"\*\*.*?\*\*"
    EXCESSIVE_CAPS_PATTERN = r"\b[A-Z]{3,}\b"

    def __init__(self):
        """Initialize the filter."""
        self.detected_issues: List[str] = []
        self.issues_fixed: int = 0

    def detect_and_score(self, text: str) -> Tuple[float, List[str]]:
        """
        Detect AI-like patterns and return a score (0-1) and list of issues.
        Higher score = more AI-like.
        """
        self.detected_issues = []
        issues_found = 0
        total_checks = 0

        # Check grandiose language
        for pattern in self.GRANDIOSE_PATTERNS:
            total_checks += 1
            if re.search(pattern, text, re.IGNORECASE):
                issues_found += 1
                self.detected_issues.append("Grandiose language detected")
                break

        # Check bland analysis
        total_checks += 1
        if re.search(r"(" + "|".join(p.replace(r"\b", "").replace(r"\s", " ") for p in self.BLAND_ANALYSIS_PATTERNS) + ")", text, re.IGNORECASE):
            issues_found += 1
            self.detected_issues.append("Bland analysis patterns detected")

        # Check promotional words
        text_lower = text.lower()
        total_checks += 1
        for word in self.PROMOTIONAL_WORDS:
            if word.lower() in text_lower:
                issues_found += 1
                self.detected_issues.append(f"Promotional language: '{word}'")
                break

        # Check didactic disclaimers
        total_checks += 1
        if any(re.search(pattern, text, re.IGNORECASE) for pattern in self.DIDACTIC_PATTERNS):
            issues_found += 1
            self.detected_issues.append("Didactic disclaimer detected")

        # Check vague attributions
        total_checks += 1
        if any(re.search(pattern, text, re.IGNORECASE) for pattern in self.VAGUE_ATTRIBUTION_PATTERNS):
            issues_found += 1
            self.detected_issues.append("Vague attribution detected")

        # Check negative parallelisms
        total_checks += 1
        if any(re.search(pattern, text) for pattern in self.NEGATIVE_PARALLELISM_PATTERNS):
            issues_found += 1
            self.detected_issues.append("Negative parallelism pattern detected")

        # Check excessive em dashes (more than 2)
        total_checks += 1
        emdash_count = text.count("—")
        if emdash_count > 2:
            issues_found += 1
            self.detected_issues.append(f"Excessive em dashes ({emdash_count})")

        # Check excessive bold (more than 2 instances)
        total_checks += 1
        bold_count = len(re.findall(self.EXCESSIVE_BOLD_PATTERN, text))
        if bold_count > 2:
            issues_found += 1
            self.detected_issues.append(f"Excessive bold formatting ({bold_count} instances)")

        # Check rule of three frequency (shouldn't appear more than once naturally)
        total_checks += 1
        rule_of_three_count = len(re.findall(self.RULE_OF_THREE_PATTERN, text))
        if rule_of_three_count > 2:
            issues_found += 1
            self.detected_issues.append(f"Multiple 'rule of three' patterns ({rule_of_three_count})")

        # Calculate AI-likeness score
        ai_score = issues_found / total_checks if total_checks > 0 else 0.0
        return min(ai_score, 1.0), self.detected_issues

    def filter(self, text: str) -> str:
        """
        Remove/reduce AI patterns from text.
        Returns cleaned text.
        """
        filtered = text
        self.issues_fixed = 0

        # Remove grandiose language
        for pattern in self.GRANDIOSE_PATTERNS:
            if re.search(pattern, filtered, re.IGNORECASE):
                filtered = re.sub(pattern, "", filtered, flags=re.IGNORECASE)
                self.issues_fixed += 1

        # Remove didactic disclaimers
        for pattern in self.DIDACTIC_PATTERNS:
            before = filtered
            filtered = re.sub(pattern + r"\s*", "", filtered, flags=re.IGNORECASE)
            if before != filtered:
                self.issues_fixed += 1

        # Reduce excessive em dashes
        emdash_count = filtered.count("—")
        if emdash_count > 2:
            # Replace some em dashes with commas or periods
            filtered = re.sub(r"—", ", ", filtered, count=emdash_count - 2)
            self.issues_fixed += 1

        # Reduce excessive bold
        bold_matches = re.findall(self.EXCESSIVE_BOLD_PATTERN, filtered)
        if len(bold_matches) > 2:
            # Remove bold from first few matches, keep last one or two
            for i, match in enumerate(bold_matches[:-2]):
                cleaned = match.replace("**", "")
                filtered = filtered.replace(match, cleaned, 1)
                self.issues_fixed += 1

        # Reduce rule of three if excessive
        rule_of_three_matches = re.findall(self.RULE_OF_THREE_PATTERN, filtered)
        if len(rule_of_three_matches) > 2:
            # Only keep first instance
            for match in rule_of_three_matches[1:]:
                # Replace "A, B, and C" with "A and B" to break the pattern
                parts = [p.strip() for p in match.split(",")]
                if len(parts) >= 3:
                    replacement = f"{parts[0]} and {parts[-1]}"
                    filtered = filtered.replace(match, replacement, 1)
                    self.issues_fixed += 1

        # Clean up formatting
        filtered = re.sub(r"\s+", " ", filtered).strip()

        return filtered

    def process(self, text: str, apply_filter: bool = True) -> Dict:
        """
        Full processing: detect issues, optionally filter, return report.

        Args:
            text: Input text to process
            apply_filter: Whether to apply filtering (default True)

        Returns:
            Dict with original text, filtered text, ai_score, detected_issues, issues_fixed
        """
        ai_score, issues = self.detect_and_score(text)

        filtered_text = text
        if apply_filter:
            filtered_text = self.filter(text)

        result = {
            "original_text": text,
            "filtered_text": filtered_text,
            "ai_score": round(ai_score, 3),
            "detected_issues": issues,
            "issues_fixed": self.issues_fixed,
            "needs_manual_review": ai_score > 0.5,  # Flag for manual review if very AI-like
        }

        return result


# Singleton instance
_filter_instance = None


def get_ai_filter() -> AIDetectionFilter:
    """Get singleton instance of AI detection filter."""
    global _filter_instance
    if _filter_instance is None:
        _filter_instance = AIDetectionFilter()
    return _filter_instance
