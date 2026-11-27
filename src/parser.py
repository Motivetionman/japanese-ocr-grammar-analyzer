from typing import List, Dict, Any
from sudachipy import tokenizer
from sudachipy import dictionary

class JapaneseParser:
    def __init__(self):
        # We use the 'small' dictionary as specified in our setup to keep it lightweight.
        # Alternatively, 'core' or 'full' could be used if installed.
        self.tokenizer_obj = dictionary.Dictionary(dict="small").create()
        # Mode C: Longest valid words (best for UI presentation / readability)
        # E.g. "選挙管理委員会" instead of splitting it.
        self.mode = tokenizer.Tokenizer.SplitMode.C

    def parse(self, text: str) -> List[Dict[str, Any]]:
        """
        Parses a Japanese text string into a list of word tokens with POS and dictionary forms.
        """
        if not text:
            return []

        tokens = self.tokenizer_obj.tokenize(text, self.mode)
        parsed_result = []

        for token in tokens:
            pos_tuple = token.part_of_speech()
            # pos_tuple is usually a tuple of up to 6 strings:
            # (POS1, POS2, POS3, POS4, conjugation type, conjugation form)
            main_pos = pos_tuple[0] if len(pos_tuple) > 0 else "Unknown"
            sub_pos = pos_tuple[1] if len(pos_tuple) > 1 else ""
            
            # Conjugation details
            conj_type = pos_tuple[4] if len(pos_tuple) > 4 and pos_tuple[4] != "*" else None
            conj_form = pos_tuple[5] if len(pos_tuple) > 5 and pos_tuple[5] != "*" else None

            # Get the surface form (how it appears in text)
            surface = token.surface()
            
            # Dictionary form (normalized form)
            dict_form = token.dictionary_form()
            
            # Reading (in Katakana, sometimes empty for symbols)
            reading = token.reading_form()

            # We can classify the general type for UI color coding
            color_group = self._get_color_group(main_pos)

            parsed_result.append({
                "surface": surface,
                "dictionary_form": dict_form,
                "reading": reading,
                "part_of_speech": main_pos,
                "sub_pos": sub_pos,
                "conjugation_type": conj_type,
                "conjugation_form": conj_form,
                "color_group": color_group
            })

        return parsed_result

    def _get_color_group(self, main_pos: str) -> str:
        """
        Maps Japanese POS to a general category for UI color coding.
        """
        if main_pos == "名詞" or main_pos == "代名詞":
            return "noun"
        elif main_pos == "動詞":
            return "verb"
        elif main_pos == "形容詞":
            return "adjective"
        elif main_pos == "助詞":
            return "particle"
        elif main_pos == "助動詞":
            return "auxiliary"
        elif main_pos == "副詞":
            return "adverb"
        elif main_pos == "接続詞":
            return "conjunction"
        else:
            return "other"
