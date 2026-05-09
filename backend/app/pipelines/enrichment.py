from collections import defaultdict

import nltk
import spacy

from app.pipelines.types import NormalizedProductRecord

COLORS = {
    "black",
    "white",
    "beige",
    "camel",
    "khaki",
    "green",
    "olive",
    "pink",
    "rose",
    "blue",
    "navy",
    "brown",
    "mauve",
    "grey",
    "gray",
    "cream",
}
MATERIALS = {"satin", "linen", "jersey", "cotton", "chiffon", "crepe", "denim", "silk"}
STYLES = {"oversized", "minimal", "flowy", "layered", "sporty", "premium", "casual", "formal"}
SEASONS = {"ramadan", "eid", "summer", "winter", "spring", "autumn", "back to school"}


def load_spacy_model():
    try:
        return spacy.load("xx_ent_wiki_sm")
    except OSError:
        return spacy.blank("xx")


class NLPEnrichmentPipeline:
    def __init__(self) -> None:
        self.nlp = load_spacy_model()

    def enrich(self, records: list[NormalizedProductRecord]) -> list[NormalizedProductRecord]:
        try:
            nltk.data.find("tokenizers/punkt")
        except LookupError:
            pass

        for record in records:
            combined_text = " ".join(
                [record.product_name_original, record.description_text, " ".join(record.normalized_title_tokens)]
            ).lower()
            doc = self.nlp(combined_text)
            words = [token.text.strip() for token in doc if token.text.strip()]

            tags = defaultdict(list)
            tags["keywords"] = self._extract_keywords(words)
            tags["colors"] = sorted({word for word in words if word in COLORS})
            tags["materials"] = sorted({word for word in words if word in MATERIALS})
            tags["styles"] = sorted({word for word in words if word in STYLES})
            tags["seasons"] = sorted({phrase for phrase in SEASONS if phrase in combined_text})
            record.tags = dict(tags)
        return records

    def _extract_keywords(self, words: list[str]) -> list[str]:
        clean = [word for word in words if len(word) > 2]
        bigrams = [" ".join(gram) for gram in nltk.ngrams(clean, 2)] if len(clean) > 1 else []
        keywords = clean[:8] + bigrams[:4]
        return list(dict.fromkeys(keywords))[:12]

