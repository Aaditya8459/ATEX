
import re
from dataclasses import dataclass
from html.parser import HTMLParser


@dataclass(frozen=True)
class RuleCandidate:
    rule_key: str
    raw_value: str
    evidence_excerpt: str
    verification_status: str = "needs_human_review"


# Each rule has its own label and expected value format.
# This prevents surrounding document text from becoming the raw value.

RULE_PATTERNS = {
    "daily_drawdown": (
        r"daily\s+(?:drawdown|loss)(?:\s+limit)?",
        r"\d+(?:\.\d+)?\s*%",
    ),
    "maximum_drawdown": (
        r"(?:maximum|max)\s+(?:drawdown|loss)(?:\s+limit)?",
        r"\d+(?:\.\d+)?\s*%",
    ),
    "profit_target": (
        r"(?:profit\s+target|target\s+profit)",
        r"\d+(?:\.\d+)?\s*%",
    ),
    "profit_split": (
        r"(?:profit\s+split|profit\s+share)",
        r"\d+(?:\.\d+)?\s*%",
    ),
    "minimum_trading_days": (
        r"minimum\s+(?:trading|profitable)\s+days",
        r"\d+(?:\s+days?)?(?![\w.])",
    ),
    "payout_frequency": (
        r"(?:payout|withdrawal)\s+(?:frequency|every)",
        r"(?:bi[\s-]?weekly|semi[\s-]?monthly|weekly|monthly|daily|"
        r"on[\s-]?demand|every\s+\d+\s+days?)",
    ),
}


class VisibleTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in {"script", "style", "noscript"}:
            self.hidden_depth += 1

    def handle_endtag(self, tag):
        if tag.lower() in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data):
        if not self.hidden_depth and data.strip():
            self.parts.append(data.strip())


def extract_visible_text(content: str, content_type: str) -> str:
    if content_type != "text/html":
        return content

    parser = VisibleTextParser()
    parser.feed(content)
    return " ".join(parser.parts)


def extract_rule_candidates(content: str) -> list[RuleCandidate]:
    candidates: list[RuleCandidate] = []

    # Normalize whitespace while retaining readable evidence.
    normalized = re.sub(r"\s+", " ", content)

    for rule_key, (label_pattern, value_pattern) in RULE_PATTERNS.items():

        pattern = (
            rf"(?P<label>{label_pattern})"
            rf"\s*"
            rf"(?:(?:is|of|at)\s+|[:=]\s*)?"
            rf"(?P<value>{value_pattern})"
            rf"(?![\w])"
        )

        for match in re.finditer(
            pattern,
            normalized,
            flags=re.IGNORECASE,
        ):
            raw_value = match.group("value").strip()

            # Evidence is retained separately from the extracted value.
            evidence_start = max(0, match.start("label") - 60)
            evidence_end = min(len(normalized), match.end("value") + 60)

            evidence_excerpt = normalized[
                evidence_start:evidence_end
            ].strip()

            candidates.append(
                RuleCandidate(
                    rule_key=rule_key,
                    raw_value=raw_value,
                    evidence_excerpt=evidence_excerpt,
                    verification_status="needs_human_review",
                )
            )

    return candidates
