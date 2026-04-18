#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
DATASET_FILE = ROOT / "data.yaml"


def parse_dataset_yaml(path: Path) -> dict[str, object]:
    names: list[str] = []
    raw = path.read_text(encoding="utf-8").splitlines()
    data: dict[str, object] = {"names": names}
    in_names = False

    for line in raw:
        stripped = line.strip()
        if not stripped:
            continue

        if stripped == "names:":
            in_names = True
            continue

        if in_names and stripped.startswith("- "):
            names.append(stripped[2:].strip())
            continue

        if ":" in stripped:
            in_names = False
            key, value = stripped.split(":", 1)
            data[key.strip()] = value.strip()

    if "nc" in data:
        data["nc"] = int(str(data["nc"]))

    return data


def validate_dataset_contract(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    if not DATASET_FILE.exists():
        return [f"Arquivo ausente: {DATASET_FILE.relative_to(root)}"]

    data = parse_dataset_yaml(DATASET_FILE)
    names = data["names"]
    nc = data.get("nc")
    dataset_path = data.get("path")
    train = data.get("train")
    val = data.get("val")

    if dataset_path != ".":
        errors.append("data.yaml deve usar path local '.' para treino no repositorio.")

    if not isinstance(names, list) or not names:
        errors.append("Lista de names ausente ou vazia.")

    if len(set(names)) != len(names):
        errors.append("Classes duplicadas em names.")

    if nc != len(names):
        errors.append(f"nc ({nc}) difere da quantidade de names ({len(names)}).")

    for split_name, split_path in (("train", train), ("val", val)):
        if not split_path:
            errors.append(f"Split {split_name} ausente em data.yaml.")
            continue

        split_dir = root / str(split_path)
        if not split_dir.is_dir():
            errors.append(f"Diretorio do split {split_name} ausente: {split_dir.relative_to(root)}")

        labels_dir = root / "labels" / split_name
        if not labels_dir.is_dir():
            errors.append(f"Diretorio de labels do split {split_name} ausente: {labels_dir.relative_to(root)}")

    return errors


def main() -> int:
    errors = validate_dataset_contract()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: contrato do dataset validado com sucesso.")
    print(f"- {DATASET_FILE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
