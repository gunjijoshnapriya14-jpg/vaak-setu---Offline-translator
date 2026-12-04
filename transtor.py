"""
Vaak Setu - Offline Translation Engine
Department: CSE - Data Science | College Mini Project

This module implements the core offline translation system.
It loads multilingual dictionary and phrase data from JSON without requiring
any external APIs, internet connection, or third-party libraries.
It supports bidirectional translation between:
- English
- Telugu (తెలుగు)
- Hindi (हिन्दी)
- Tamil (தமிழ்)
- Kannada (ಕನ್ನಡ)
"""

import json
import os
import unicodedata
from typing import Dict, Any, List, Optional, Tuple


class OfflineTranslator:
    """
    Offline Rule-Based and Dictionary-Based Translation Engine.
    Uses multi-tiered matching:
    1. Exact full-sentence phrase match.
    2. Multi-word phrase chunk matching (greedy n-grams).
    3. Word-level vocabulary lookup with punctuation preservation.
    """

    SUPPORTED_LANGUAGES = {
        "English": "english",
        "Telugu": "telugu",
        "Hindi": "hindi",
        "Tamil": "tamil",
        "Kannada": "kannada"
    }

    CODE_TO_NAME = {v: k for k, v in SUPPORTED_LANGUAGES.items()}

    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize the offline translator and load translation datasets.
        """
        if data_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            data_path = os.path.join(base_dir, "data", "translations.json")

        self.data_path = data_path
        self.phrases_list: List[Dict[str, str]] = []
        self.vocabulary_list: List[Dict[str, str]] = []

        # In-memory lookup indices: {lang_code: {normalized_text: concept_dict}}
        self.phrase_index: Dict[str, Dict[str, Dict[str, str]]] = {
            code: {} for code in self.SUPPORTED_LANGUAGES.values()
        }
        self.vocab_index: Dict[str, Dict[str, Dict[str, str]]] = {
            code: {} for code in self.SUPPORTED_LANGUAGES.values()
        }

        self.load_data()

    def normalize_key(self, text: str) -> str:
        """
        Normalize text for dictionary keys:
        - Unicode NFC normalization
        - Strip leading/trailing whitespaces
        - Lowercase (for Latin scripts)
        - Preserve Indic scripts, vowel marks (matras), letters, and numbers
        - Strip punctuation and symbols
        """
        if not text:
            return ""
        text = unicodedata.normalize("NFC", text.strip().lower())
        cleaned = "".join(
            c for c in text
            if unicodedata.category(c)[0] in ("L", "M", "N") or c.isspace() or c == "_"
        )
        return " ".join(cleaned.split())

    def load_data(self) -> None:
        """
        Load JSON data file and build in-memory bidirectional indices.
        """
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(
                f"Translation data file not found at: {self.data_path}\n"
                f"Please ensure data/translations.json exists."
            )

        with open(self.data_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.phrases_list = data.get("phrases", [])
        self.vocabulary_list = data.get("vocabulary", [])

        # Build phrase index
        for entry in self.phrases_list:
            for lang_code in self.SUPPORTED_LANGUAGES.values():
                val = entry.get(lang_code, "")
                if val:
                    norm_key = self.normalize_key(val)
                    if norm_key:
                        self.phrase_index[lang_code][norm_key] = entry

        # Build vocabulary index
        for entry in self.vocabulary_list:
            for lang_code in self.SUPPORTED_LANGUAGES.values():
                val = entry.get(lang_code, "")
                if val:
                    norm_key = self.normalize_key(val)
                    if norm_key:
                        self.vocab_index[lang_code][norm_key] = entry

    def get_stats(self) -> Dict[str, int]:
        """Return dataset statistics."""
        return {
            "phrases_count": len(self.phrases_list),
            "vocabulary_count": len(self.vocabulary_list),
            "total_entries": len(self.phrases_list) + len(self.vocabulary_list),
            "languages_count": len(self.SUPPORTED_LANGUAGES)
        }

    def _resolve_lang_code(self, lang_name_or_code: str) -> str:
        """Resolve either language display name or code into lowercase language code."""
        cleaned = lang_name_or_code.strip()
        if cleaned in self.SUPPORTED_LANGUAGES:
            return self.SUPPORTED_LANGUAGES[cleaned]
        lower = cleaned.lower()
        if lower in self.SUPPORTED_LANGUAGES.values():
            return lower
        for name, code in self.SUPPORTED_LANGUAGES.items():
            if name.lower() == lower:
                return code
        raise ValueError(f"Unsupported language: '{lang_name_or_code}'. Supported: {list(self.SUPPORTED_LANGUAGES.keys())}")

    def _tokenize(self, text: str) -> List[Tuple[str, str]]:
        """
        Tokenize input text into (token_string, token_type).
        Types:
        - 'word': letters, combining marks (matras), numbers
        - 'space': whitespace sequences
        - 'punct': punctuation and symbols
        """
        tokens: List[Tuple[str, str]] = []
        current_token: List[str] = []
        current_type: Optional[str] = None

        for char in text:
            if char.isspace():
                char_type = "space"
            elif unicodedata.category(char)[0] in ("L", "M", "N") or char == "_":
                char_type = "word"
            else:
                char_type = "punct"

            if current_type is None:
                current_type = char_type
                current_token.append(char)
            elif char_type == current_type and char_type != "punct":
                current_token.append(char)
            else:
                tokens.append(("".join(current_token), current_type))
                current_token = [char]
                current_type = char_type

        if current_token and current_type is not None:
            tokens.append(("".join(current_token), current_type))

        return tokens

    def translate(self, text: str, source_lang: str, target_lang: str) -> Dict[str, Any]:
        """
        Translate input text from source_lang to target_lang.
        """
        if text is None or not text.strip():
            return {
                "translated_text": "",
                "source_lang": source_lang,
                "target_lang": target_lang,
                "method": "empty",
                "match_ratio": 100.0,
                "words_total": 0,
                "words_matched": 0
            }

        src_code = self._resolve_lang_code(source_lang)
        tgt_code = self._resolve_lang_code(target_lang)

        src_name = self.CODE_TO_NAME[src_code]
        tgt_name = self.CODE_TO_NAME[tgt_code]

        # Case 1: Same language selected
        if src_code == tgt_code:
            words = text.strip().split()
            return {
                "translated_text": text.strip(),
                "source_lang": src_name,
                "target_lang": tgt_name,
                "method": "identity",
                "match_ratio": 100.0,
                "words_total": len(words),
                "words_matched": len(words)
            }

        raw_text = text.strip()

        # Check for ending punctuation
        end_punct = ""
        if raw_text and unicodedata.category(raw_text[-1])[0] in ("P", "S"):
            end_punct = raw_text[-1]

        # Tier 1: Check Exact Full Phrase Match
        norm_full = self.normalize_key(raw_text)
        if norm_full in self.phrase_index[src_code]:
            entry = self.phrase_index[src_code][norm_full]
            target_phrase = entry.get(tgt_code, "")
            if target_phrase:
                final_text = target_phrase + (end_punct if end_punct and not target_phrase.endswith(end_punct) else "")
                words = norm_full.split()
                return {
                    "translated_text": final_text,
                    "source_lang": src_name,
                    "target_lang": tgt_name,
                    "method": "exact_phrase",
                    "match_ratio": 100.0,
                    "words_total": len(words),
                    "words_matched": len(words)
                }

        # Check Tier 1.5: Exact Single Vocabulary Word Match
        if norm_full in self.vocab_index[src_code]:
            entry = self.vocab_index[src_code][norm_full]
            target_word = entry.get(tgt_code, "")
            if target_word:
                final_text = target_word + (end_punct if end_punct and not target_word.endswith(end_punct) else "")
                words = norm_full.split()
                return {
                    "translated_text": final_text,
                    "source_lang": src_name,
                    "target_lang": tgt_name,
                    "method": "exact_phrase",
                    "match_ratio": 100.0,
                    "words_total": len(words),
                    "words_matched": len(words)
                }

        # Tier 2: Tokenized Greedy N-Gram and Word Lookup
        token_tuples = self._tokenize(raw_text)
        translated_output: List[str] = []
        words_total = 0
        words_matched = 0

        i = 0
        num_tokens = len(token_tuples)

        while i < num_tokens:
            tok_str, tok_type = token_tuples[i]

            if tok_type != "word":
                translated_output.append(tok_str)
                i += 1
                continue

            matched_chunk = False

            # Check 3-word chunk: word space word space word
            if i + 4 < num_tokens:
                t1, type1 = token_tuples[i]
                s1, type_s1 = token_tuples[i+1]
                t2, type2 = token_tuples[i+2]
                s2, type_s2 = token_tuples[i+3]
                t3, type3 = token_tuples[i+4]

                if type1 == "word" and type_s1 == "space" and type2 == "word" and type_s2 == "space" and type3 == "word":
                    candidate = f"{t1} {t2} {t3}"
                    norm_c = self.normalize_key(candidate)
                    if norm_c in self.phrase_index[src_code]:
                        target_chunk = self.phrase_index[src_code][norm_c].get(tgt_code, "")
                        if target_chunk:
                            translated_output.append(target_chunk)
                            words_total += 3
                            words_matched += 3
                            i += 5
                            matched_chunk = True
                            continue

            # Check 2-word chunk: word space word
            if not matched_chunk and i + 2 < num_tokens:
                t1, type1 = token_tuples[i]
                s1, type_s1 = token_tuples[i+1]
                t2, type2 = token_tuples[i+2]

                if type1 == "word" and type_s1 == "space" and type2 == "word":
                    candidate = f"{t1} {t2}"
                    norm_c = self.normalize_key(candidate)
                    if norm_c in self.phrase_index[src_code]:
                        target_chunk = self.phrase_index[src_code][norm_c].get(tgt_code, "")
                        if target_chunk:
                            translated_output.append(target_chunk)
                            words_total += 2
                            words_matched += 2
                            i += 3
                            matched_chunk = True
                            continue

            # Single word lookup
            norm_word = self.normalize_key(tok_str)
            words_total += 1

            if norm_word in self.vocab_index[src_code]:
                target_word = self.vocab_index[src_code][norm_word].get(tgt_code, tok_str)
                translated_output.append(target_word)
                words_matched += 1
            elif norm_word in self.phrase_index[src_code]:
                target_word = self.phrase_index[src_code][norm_word].get(tgt_code, tok_str)
                translated_output.append(target_word)
                words_matched += 1
            else:
                translated_output.append(tok_str)

            i += 1

        translated_text = "".join(translated_output).strip()
        ratio = (words_matched / words_total * 100.0) if words_total > 0 else 0.0

        return {
            "translated_text": translated_text,
            "source_lang": src_name,
            "target_lang": tgt_name,
            "method": "token_lookup",
            "match_ratio": round(ratio, 1),
            "words_total": words_total,
            "words_matched": words_matched
        }
