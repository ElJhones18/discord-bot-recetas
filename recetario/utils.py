import hashlib
import re
from typing import Any, Dict, List, Sequence


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def split_ingredients(raw: str) -> List[str]:
    cleaned = raw.replace(",", " ").replace(" y ", " ")
    return [part.strip() for part in cleaned.split() if part.strip()]


def chunk_text(lines: Sequence[str], limit: int = 1024) -> List[str]:
    chunks: List[str] = []
    current = ""

    for line in lines:
        candidate = f"{current}{line}\n"
        if len(candidate) > limit and current:
            chunks.append(current.rstrip())
            current = f"{line}\n"
        else:
            current = candidate

    if current:
        chunks.append(current.rstrip())

    return chunks or ["Sin datos disponibles."]


def stable_index(seed_value: str, size: int) -> int:
    if size <= 0:
        return 0
    digest = hashlib.sha256(seed_value.encode("utf-8")).hexdigest()
    return int(digest[:12], 16) % size


def extract_ingredients(meal: Dict[str, Any]) -> List[str]:
    ingredients: List[str] = []
    for index in range(1, 21):
        ingredient = (meal.get(f"strIngredient{index}") or "").strip()
        measure = (meal.get(f"strMeasure{index}") or "").strip()
        if ingredient:
            ingredients.append(f"{measure} {ingredient}".strip())
    return ingredients


def extract_steps(instructions: str) -> List[str]:
    raw_parts = re.split(r"\r?\n+", instructions or "")
    steps: List[str] = []
    for part in raw_parts:
        normalized = part.strip()
        if normalized:
            steps.extend(segment.strip() for segment in re.split(r"(?<=[.!?])\s+", normalized) if segment.strip())
    return steps or ["No hay instrucciones disponibles."]
