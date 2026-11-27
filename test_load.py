import traceback
from manga_ocr import MangaOcr

try:
    MangaOcr(pretrained_model_name_or_path='dist/JapaneseOcrGrammar/_internal/local_model')
    print("SUCCESS")
except Exception as e:
    print(traceback.format_exc())
