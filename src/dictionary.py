import json
import os
import requests
from typing import Dict, Any, Optional

class JishoAPI:
    def __init__(self, cache_file: str = "jisho_cache.json"):
        self.base_url = "https://jisho.org/api/v1/search/words"
        self.cache_file = cache_file
        self.cache = self._load_cache()

    def _load_cache(self) -> Dict[str, Any]:
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_cache(self):
        try:
            with open(self.cache_file, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def lookup(self, word: str) -> Optional[Dict[str, Any]]:
        """
        Looks up a word in Jisho.org. Returns the most relevant result.
        """
        if not word:
            return None

        # Check cache first
        if word in self.cache:
            return self.cache[word]

        try:
            response = requests.get(self.base_url, params={"keyword": word}, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            if data.get("data") and len(data["data"]) > 0:
                # Get the first (most relevant) result
                first_result = data["data"][0]
                
                # Extract simplified meaning and reading
                jlpt = first_result.get("jlpt", [])
                senses = first_result.get("senses", [])
                
                english_definitions = []
                if senses:
                    english_definitions = senses[0].get("english_definitions", [])
                
                result = {
                    "word": word,
                    "jlpt": jlpt[0] if jlpt else None,
                    "english_definitions": english_definitions,
                    "is_common": first_result.get("is_common", False)
                }
                
                # Update cache
                self.cache[word] = result
                self._save_cache()
                return result
            else:
                # Cache empty result to avoid repeating failed lookups
                self.cache[word] = None
                self._save_cache()
                return None
                
        except Exception as e:
            print(f"Jisho lookup failed for '{word}': {e}")
            return None
