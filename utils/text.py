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
        acc.load(omograph_model_size="big")
        return acc.process_all(text)
    except Exception:
        return text
