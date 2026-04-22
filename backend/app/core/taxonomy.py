from __future__ import annotations

import unicodedata


CANONICAL_MATERIAL_LABELS = ("papel", "plastico", "vidro", "metal", "lixo_geral")

DISPLAY_LABELS_PT_BR = {
    "papel": "Papel",
    "plastico": "Plastico",
    "vidro": "Vidro",
    "metal": "Metal",
    "lixo_geral": "Lixo Geral",
}

LABEL_ALIASES = {
    "papel": "papel",
    "paper": "papel",
    "cardboard": "papel",
    "carton": "papel",
    "papelao": "papel",
    "plastico": "plastico",
    "plastic": "plastico",
    "vidro": "vidro",
    "glass": "vidro",
    "metal": "metal",
    "tin can": "metal",
    "aluminum": "metal",
    "aluminium": "metal",
    "lixo_geral": "lixo_geral",
    "garbage bag": "lixo_geral",
    "trash bag": "lixo_geral",
    "unlabeled litter": "lixo_geral",
    "food waste": "lixo_geral",
    "battery": "lixo_geral",
    "shoe": "lixo_geral",
    "cigarette": "lixo_geral",
    "styrofoam piece": "lixo_geral",
}

MATERIAL_COLORS = {
    "papel": (255, 144, 30),
    "plastico": (0, 69, 255),
    "vidro": (50, 205, 50),
    "metal": (0, 215, 255),
    "lixo_geral": (72, 72, 72),
}


def normalize_label_key(label: str) -> str:
    normalized = unicodedata.normalize("NFKD", label.strip().lower())
    return "".join(char for char in normalized if not unicodedata.combining(char))


def canonicalize_material_label(label: str) -> str:
    normalized = normalize_label_key(label)
    return LABEL_ALIASES.get(normalized, normalized)


def get_material_display_label(label: str) -> str:
    canonical = canonicalize_material_label(label)
    if canonical in DISPLAY_LABELS_PT_BR:
        return DISPLAY_LABELS_PT_BR[canonical]
    return canonical.replace("_", " ").replace("-", " ").title()


def resolve_material_color(label: str) -> tuple[int, int, int]:
    return MATERIAL_COLORS.get(canonicalize_material_label(label), (255, 255, 255))
