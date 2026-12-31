"""Reuse the kit's curated browse fields when rebuilding an existing entry."""

import json
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "kit"


def classification(key, *, recipe=False):
    directory, filename = ("recipes", "recipe.json") if recipe else ("originals", "metadata.json")
    saved = json.loads((KIT / directory / key / filename).read_bytes())
    fields = ("kind", "category", "section", "alsoIn", "tags", "materials", "styles")
    return {field: saved[field] for field in fields if field in saved}
