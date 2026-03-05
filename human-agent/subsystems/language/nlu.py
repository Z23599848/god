import re
from typing import Any, Dict, List
from core.base import AgentState, Subsystem

# Simple keyword maps for lightweight intent detection
INTENT_KEYWORDS: Dict[str, List[str]] = {
    "command":     ["do", "run", "execute", "open", "go to", "navigate", "search", "find", "research", "audit", "compress", "check"],
    "question":    ["what", "why", "how", "when", "where", "who", "?"],
    "inform":      ["is", "are", "was", "were", "the", "a ", "this", "that"],


    "greeting":    ["hello", "hi", "hey", "good morning", "good afternoon"],
    "farewell":    ["bye", "goodbye", "see you", "later", "quit"],
    "affirmation": ["yes", "ok", "okay", "sure", "alright", "go ahead", "please"],
    "negation":    ["no", "don't", "stop", "cancel", "abort"],
}

SENTIMENT_WORDS: Dict[str, float] = {
    "great": 0.8, "good": 0.5, "nice": 0.4, "love": 0.9, "excellent": 0.9,
    "bad": -0.5, "terrible": -0.9, "hate": -0.9, "wrong": -0.5, "error": -0.4,
    "interesting": 0.3, "ok": 0.1, "fine": 0.1,
}


class NaturalLanguageUnderstanding(Subsystem):
    """
    Lightweight NLU — detects intent, extracts entities, and estimates sentiment
    from raw text without requiring an API call.
    """

    def __init__(self, name: str = "NLU"):
        super().__init__(name)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        # Pull text from sensory input or perceptual gestalt
        raw = ""
        si = state.sensory_input or {}
        pg = state.perceptual_gestalt or {}
        if isinstance(si, dict):
            raw = si.get("browser_content", "") or si.get("text", "")
        if not raw:
            raw = pg.get("context", "") or pg.get("integrated_summary", "")
        raw = str(raw)[:500]  # work with first 500 chars

        intent = self._detect_intent(raw)
        entities = self._extract_entities(raw)
        sentiment = self._estimate_sentiment(raw)

        nlu_result = {
            "intent": intent,
            "entities": entities,
            "sentiment": round(sentiment, 3),
            "raw_excerpt": raw[:120],
        }
        return {"nlu_result": nlu_result}

    def _detect_intent(self, text: str) -> str:
        lower = text.lower()
        best = "inform"
        for intent, keywords in INTENT_KEYWORDS.items():
            if any(kw in lower for kw in keywords):
                best = intent
                break
        return best

    def _extract_entities(self, text: str) -> List[str]:
        # Very lightweight: pull URLs and capitalised noun-like words
        urls = re.findall(r"https?://\S+", text)
        caps = re.findall(r"\b[A-Z][a-z]{2,}\b", text)
        return list(set(urls + caps))[:8]

    def _estimate_sentiment(self, text: str) -> float:
        lower = text.lower()
        total = 0.0
        count = 0
        for word, score in SENTIMENT_WORDS.items():
            if word in lower:
                total += score
                count += 1
        return total / max(count, 1) if count else 0.0
