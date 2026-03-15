"""Text tools: word count, summarise, and translate stubs."""

from __future__ import annotations

import json
import re
from typing import Any

from ..base import BaseTool


class WordCount(BaseTool):
    """Count words, characters, and lines in text."""

    name = "word_count"
    description = "Count the number of words, characters, lines, and sentences in the provided text."

    def execute(self, text: str) -> str:
        """Count text statistics.

        Args:
            text: The text to analyse.
        """
        words = len(text.split())
        characters = len(text)
        characters_no_spaces = len(text.replace(" ", ""))
        lines = text.count("\n") + (1 if text else 0)
        sentences = len(re.split(r"[.!?]+", text.strip())) - 1 if text.strip() else 0

        return json.dumps({
            "words": words,
            "characters": characters,
            "characters_no_spaces": characters_no_spaces,
            "lines": lines,
            "sentences": max(sentences, 0),
        }, indent=2)


class Summarize(BaseTool):
    """Produce a simple extractive summary of text."""

    name = "summarize"
    description = "Produce a short extractive summary by selecting the most representative sentences from the text."

    def execute(self, text: str, num_sentences: int = 3) -> str:
        """Summarise text.

        Args:
            text: The text to summarise.
            num_sentences: Number of sentences to include in the summary.
        """
        # Simple extractive: pick sentences with the most common non-stop words.
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        if len(sentences) <= num_sentences:
            return text.strip()

        # Build word frequency map (lowered, alpha-only tokens > 3 chars).
        words = re.findall(r"[a-zA-Z]{4,}", text.lower())
        freq: dict[str, int] = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1

        # Score each sentence.
        scored = []
        for idx, sent in enumerate(sentences):
            tokens = re.findall(r"[a-zA-Z]{4,}", sent.lower())
            score = sum(freq.get(t, 0) for t in tokens)
            scored.append((score, idx, sent))

        scored.sort(reverse=True)
        selected = sorted(scored[:num_sentences], key=lambda x: x[1])
        return " ".join(s[2] for s in selected)


class Translate(BaseTool):
    """Translate text between languages using a free API."""

    name = "translate"
    description = "Translate text from one language to another using the MyMemory translation API (free, no key required)."

    _API_URL = "https://api.mymemory.translated.net/get"

    def execute(self, text: str, source_lang: str = "en", target_lang: str = "es") -> str:
        """Translate text.

        Args:
            text: The text to translate.
            source_lang: Source language code (e.g. "en").
            target_lang: Target language code (e.g. "es", "fr", "de").
        """
        import httpx

        try:
            params = {
                "q": text[:500],  # API free tier limit
                "langpair": f"{source_lang}|{target_lang}",
            }
            with httpx.Client(timeout=10) as client:
                resp = client.get(self._API_URL, params=params)
                resp.raise_for_status()
                data = resp.json()

            translated = data.get("responseData", {}).get("translatedText", "")
            if not translated:
                return f"Error: no translation returned. Response: {json.dumps(data)}"

            return json.dumps({
                "source": text[:500],
                "source_lang": source_lang,
                "target_lang": target_lang,
                "translation": translated,
            }, indent=2)
        except Exception as exc:
            return f"Error: {exc}"
