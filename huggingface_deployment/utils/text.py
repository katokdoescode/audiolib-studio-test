# utils/text.py
import re

def normalize_text(text: str) -> str:
    # Простая нормализация: убираем лишние пробелы, приводим переносы.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text

def split_into_paragraphs(text: str):
    # Делим по пустым строкам; при желании можно делить по длине/точкам.
    parts = [p.strip() for p in text.split("\n\n")]
    parts = [p for p in parts if p]
    return parts

def maybe_ruaccent(text: str) -> str:
    """Если установлен ruaccent, проставить ударения автоматически.
    Если нет — вернуть исходный текст.
    """
    try:
        from ruaccent import RUAccent
        acc = RUAccent()
        # Use turbo3.1 model for better accuracy and speed
        acc.load(omograph_model_size="turbo3.1", use_dictionary=True, tiny_mode=False)
        return acc.process_all(text)
    except Exception as e:
        print(f"Warning: ruaccent failed, using original text: {e}")
        return text

def maybe_ruaccent_advanced(text: str, model_size: str = "turbo3.1", use_dict: bool = True) -> str:
    """Enhanced ruaccent with configurable parameters for better voice quality."""
    try:
        from ruaccent import RUAccent
        acc = RUAccent()
        acc.load(omograph_model_size=model_size, use_dictionary=use_dict, tiny_mode=False)
        return acc.process_all(text)
    except Exception as e:
        print(f"Warning: ruaccent failed, using original text: {e}")
        return text
