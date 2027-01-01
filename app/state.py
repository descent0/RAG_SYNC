
from app.evaluator.source_credibility import assess_source


class ResearchState:

    def __init__(self):
        self.processed_items = {}
        self.evidence = []

    def is_duplicate(self, key, value):
        normalized_value = value.lower().strip()
        return normalized_value in self.processed_items.get(key, set())

    def mark_processed(self, key, value):
        normalized_value = value.lower().strip()

        if key not in self.processed_items:
            self.processed_items[key] = set()

        self.processed_items[key].add(normalized_value)

    def add_evidence(self, source_type, data):

        credibility = None

        if source_type == "webpage" and isinstance(data, dict):
            credibility = assess_source(data.get("url", ""))

        self.evidence.append({
            "source_type": source_type,
            "data": data,
            "credibility": credibility
        })
