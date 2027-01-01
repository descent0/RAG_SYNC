
import re
import unicodedata


_SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+|\n+")
_WORD = re.compile(r"\w+", re.UNICODE)


class ResearchState:

    def __init__(self):
        self.processed_items = {}
        self.evidence = []
        self._evidence_by_text = {}

    def is_duplicate(self, key, value):
        normalized_value = value.lower().strip()
        return normalized_value in self.processed_items.get(key, set())

    def mark_processed(self, key, value):
        normalized_value = value.lower().strip()

        if key not in self.processed_items:
            self.processed_items[key] = set()

        self.processed_items[key].add(normalized_value)

    def add_evidence(self, source_type, data):
        if isinstance(data, list):
            items = data
            text_fields = ("title", "snippet")
        elif isinstance(data, dict):
            items = [data]
            text_fields = ("content",)
        else:
            raise TypeError("Evidence must be a dictionary or list of dictionaries.")

        new_evidence = []

        for item in items:
            if not isinstance(item, dict):
                raise TypeError("Evidence list items must be dictionaries.")

            source_url = item.get("url")

            for field in text_fields:
                text = item.get(field)
                if not isinstance(text, str):
                    continue

                sentences = (
                    sentence.strip()
                    for sentence in _SENTENCE_BOUNDARY.split(text)
                )
                for sentence in sentences:
                    normalized = unicodedata.normalize(
                        "NFKC", sentence
                    ).casefold()
                    key = " ".join(_WORD.findall(normalized))
                    if not key:
                        continue

                    existing = self._evidence_by_text.get(key)
                    if existing:
                        if source_url and source_url not in existing["sources"]:
                            existing["sources"].append(source_url)
                        if source_type not in existing["source_types"]:
                            existing["source_types"].append(source_type)
                        continue

                    record = {
                        "text": sentence,
                        "source_types": [source_type],
                        "sources": [source_url] if source_url else [],
                    }
                    self._evidence_by_text[key] = record
                    self.evidence.append(record)
                    new_evidence.append(record)

        return new_evidence
