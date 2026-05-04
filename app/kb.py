from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    file: str
    text: str
    tags: set[str]
    country: str | None = None


COUNTRY_ALIASES = {
    "germany": ["германия", "германии", "германию", "немец", "берлин", "берлине", "germany", "berlin"],
    "france": ["франция", "франции", "францию", "француз", "париж", "париже", "france", "paris"],
}

COUNTRY_LABELS = {"germany": "Германия (Берлин)", "france": "Франция (Париж)"}

COUNTRY_FILES = {"germany": "germany_rules.txt", "france": "france_rules.txt"}

TOPIC_KEYWORDS = {
    "general": ["участв", "кто может", "анкета", "резюме", "отбор", "этап", "язык", "программа", "стажиров"],
    "deadlines": ["дедлайн", "срок", "когда", "заяв", "документ", "результат", "начало", "апрел", "май", "июн"],
    "benefits": ["жиль", "кампус", "проезд", "страхов", "сертификат", "предостав", "оплач"],
    "country": ["стипенд", "налог", "рабоч", "день", "график", "виза", "локац", "страна", "берлин", "париж", "герман", "франц", "правила"],
}

FIELD_KEYWORDS = {
    "stipend": ["стипенд", "ставк", "сколько плат"],
    "tax": ["налог"],
    "hours": ["рабоч", "день", "график", "время"],
    "visa": ["виза"],
    "location": ["локац", "страна", "город", "где"],
}


def load_documents(data_dir: str) -> list[Document]:
    base = Path(data_dir)
    mapping = {
        "general_info.txt": ({"general"}, None),
        "deadlines.txt": ({"deadlines"}, None),
        "benefits.txt": ({"benefits"}, None),
        "germany_rules.txt": ({"country"}, "germany"),
        "france_rules.txt": ({"country"}, "france"),
    }
    docs: list[Document] = []
    for filename, (tags, country) in mapping.items():
        text = (base / filename).read_text(encoding="utf-8").strip()
        docs.append(Document(file=filename, text=text, tags=set(tags), country=country))
    return docs


def normalize(text: str) -> str:
    return text.lower().replace("ё", "е")


def detect_countries(text: str) -> list[str]:
    q = normalize(text)
    found = []
    for country, aliases in COUNTRY_ALIASES.items():
        if any(alias in q for alias in aliases):
            found.append(country)
    return found


def detect_topics(text: str) -> set[str]:
    q = normalize(text)
    topics = {topic for topic, words in TOPIC_KEYWORDS.items() if any(word in q for word in words)}
    return topics or {"general"}


def is_country_specific(text: str) -> bool:
    return "country" in detect_topics(text)


def select_country_lines(text: str, doc: Document) -> str:
    q = normalize(text)
    lines = doc.text.splitlines()
    selected: list[str] = []
    for field, words in FIELD_KEYWORDS.items():
        if any(word in q for word in words):
            if field == "location":
                selected.append(lines[0])
            elif field == "stipend":
                selected.extend([ln for ln in lines if "Ставка стипендии" in ln])
            elif field == "tax":
                selected.extend([ln for ln in lines if "Налог" in ln])
            elif field == "hours":
                selected.extend([ln for ln in lines if "Рабочий день" in ln])
            elif field == "visa":
                selected.extend([ln for ln in lines if "виза" in ln.lower()])
    return "\n".join(dict.fromkeys(selected)) if selected else doc.text
