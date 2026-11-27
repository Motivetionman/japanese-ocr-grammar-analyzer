import re
from typing import List, Dict, Any

class GrammarScanner:
    """
    Scans the tokenized results or raw text for common JLPT grammar patterns.
    This provides an advanced feature to highlight patterns like "〜ている" or "〜ほうがいい".
    """
    def __init__(self):
        # We define a simple rule list.
        # In a real app, this would be loaded from a JSON database of JLPT grammar.
        self.rules = [
            {
                "pattern": r"ている|ています|ていた|ていました",
                "meaning": "Progressive / Ongoing state (is ~ing)",
                "jlpt": "N5"
            },
            {
                "pattern": r"ほうがいい",
                "meaning": "Had better / It'd be better to",
                "jlpt": "N4"
            },
            {
                "pattern": r"なければならない|なきゃいけない",
                "meaning": "Must do / Have to",
                "jlpt": "N4"
            },
            {
                "pattern": r"かもしれない",
                "meaning": "Might / May",
                "jlpt": "N4"
            }
        ]

    def scan(self, text: str) -> List[Dict[str, Any]]:
        """
        Scans the raw text for matches.
        Returns a list of matched grammar rules.
        """
        matches = []
        for rule in self.rules:
            # simple substring search or regex
            if re.search(rule["pattern"], text):
                matches.append(rule)
        return matches
