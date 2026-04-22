#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
DATASET_FILE = ROOT / "data.yaml"
DATASET_METADATA_FILE = ROOT / "datasets" / "active_dataset.json"
HOWA_MAPPING_FILE = ROOT / "datasets" / "mappings" / "howa_to_ecovida_material_v1.json"
EXPECTED_DATASET_ROOT = ROOT / "datasets" / "processed" / "ecovida-material-v1"
ARCHIVED_INVALID_DATASET = ROOT / "datasets" / "archived" / "invalid-local-v0"
EXPECTED_NAMES = ["papel", "plastico", "vidro", "metal", "lixo_geral"]
EXPECTED_SOURCE_URLS = {
    "https://www.iuii.ua.es/datasets/howa/index.html",
    "https://zenodo.org/records/3354286",
    "https://ai.bu.edu/zerowaste/",
    "https://github.com/garythung/trashnet",
}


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


def parse_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def count_files(directory: Path) -> int:
    if not directory.exists():
        return 0
    return sum(1 for file_path in directory.iterdir() if file_path.is_file() and file_path.name != ".gitkeep")


def validate_dataset_contract(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    if not DATASET_FILE.exists():
        return [f"Arquivo ausente: {DATASET_FILE.relative_to(root)}"]
    if not DATASET_METADATA_FILE.exists():
        return [f"Arquivo ausente: {DATASET_METADATA_FILE.relative_to(root)}"]
    if not HOWA_MAPPING_FILE.exists():
        return [f"Arquivo ausente: {HOWA_MAPPING_FILE.relative_to(root)}"]

    data = parse_dataset_yaml(DATASET_FILE)
    metadata = parse_json(DATASET_METADATA_FILE)
    howa_mapping = parse_json(HOWA_MAPPING_FILE)
    names = data["names"]
    nc = data.get("nc")
    dataset_path = data.get("path")
    train = data.get("train")
    val = data.get("val")
    test = data.get("test")

    expected_relative_root = EXPECTED_DATASET_ROOT.relative_to(root).as_posix()
    if dataset_path != expected_relative_root:
        errors.append(
            f"data.yaml deve apontar para {expected_relative_root!r}, nao para {dataset_path!r}."
        )

    if not isinstance(names, list) or not names:
        errors.append("Lista de names ausente ou vazia.")

    if len(set(names)) != len(names):
        errors.append("Classes duplicadas em names.")

    if names != EXPECTED_NAMES:
        errors.append(f"Taxonomia incorreta em data.yaml. Esperado: {EXPECTED_NAMES!r}.")

    if nc != len(names):
        errors.append(f"nc ({nc}) difere da quantidade de names ({len(names)}).")

    for split_name, split_path in (("train", train), ("val", val), ("test", test)):
        if not split_path:
            errors.append(f"Split {split_name} ausente em data.yaml.")
            continue

        split_dir = EXPECTED_DATASET_ROOT / str(split_path)
        if not split_dir.is_dir():
            errors.append(f"Diretorio do split {split_name} ausente: {split_dir.relative_to(root)}")

        labels_dir = EXPECTED_DATASET_ROOT / "labels" / split_name
        if not labels_dir.is_dir():
            errors.append(f"Diretorio de labels do split {split_name} ausente: {labels_dir.relative_to(root)}")

    if not isinstance(metadata, dict):
        errors.append("datasets/active_dataset.json deve conter um objeto JSON.")
        return errors

    if metadata.get("dataset_id") != "ecovida-material-v1":
        errors.append("dataset_id invalido em datasets/active_dataset.json.")

    if metadata.get("status") not in {"configured", "prepared"}:
        errors.append("status invalido em datasets/active_dataset.json.")

    if metadata.get("product_taxonomy") != EXPECTED_NAMES:
        errors.append("product_taxonomy invalida em datasets/active_dataset.json.")

    if metadata.get("archived_invalid_dataset") != "datasets/archived/invalid-local-v0":
        errors.append("archived_invalid_dataset invalido em datasets/active_dataset.json.")

    sources = metadata.get("sources")
    if not isinstance(sources, list):
        errors.append("sources deve ser uma lista em datasets/active_dataset.json.")
    else:
        source_urls = {source.get("url") for source in sources if isinstance(source, dict)}
        missing_urls = EXPECTED_SOURCE_URLS - source_urls
        for missing_url in sorted(missing_urls):
            errors.append(f"Fonte oficial ausente em datasets/active_dataset.json: {missing_url}")

    if howa_mapping != {
        "plastic": "plastico",
        "carton": "papel",
        "glass": "vidro",
        "metal": "metal",
    }:
        errors.append("Mapeamento HOWA -> ECO Vida invalido.")

    if (root / "images").exists() or (root / "labels").exists():
        errors.append("Diretorios legados images/ e labels/ nao podem continuar na raiz do projeto.")

    if not ARCHIVED_INVALID_DATASET.is_dir():
        errors.append(
            f"Dataset legado invalido deve ser arquivado em {ARCHIVED_INVALID_DATASET.relative_to(root)}."
        )

    image_counts = {
        split: count_files(EXPECTED_DATASET_ROOT / "images" / split) for split in ("train", "val", "test")
    }
    label_counts = {
        split: count_files(EXPECTED_DATASET_ROOT / "labels" / split) for split in ("train", "val", "test")
    }
    prepared = bool(metadata.get("prepared"))
    has_materialized_data = any(image_counts.values()) or any(label_counts.values())

    if prepared and not has_materialized_data:
        errors.append("prepared=true em datasets/active_dataset.json, mas nao ha arquivos locais processados.")

    if not prepared and has_materialized_data:
        errors.append("prepared=false em datasets/active_dataset.json, mas ja existem arquivos locais processados.")

    return errors


def main() -> int:
    errors = validate_dataset_contract()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: contrato do dataset validado com sucesso.")
    print(f"- {DATASET_FILE.relative_to(ROOT)}")
    print(f"- {DATASET_METADATA_FILE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
