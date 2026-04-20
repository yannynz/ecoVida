#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    ROOT / "README.md",
    ROOT / "docs" / "HOME.md",
    ROOT / "docs" / "INDEX.md",
    ROOT / "docs" / "FRONTEND_PARTNER_GUIDE.md",
    ROOT / "docs" / "PHASE0_DECISIONS.md",
    ROOT / "docs" / "DATASET_REMEDIATION.md",
    ROOT / "docs" / "TEST_STRATEGY.md",
    ROOT / "docs" / "PHASE_REPORT_TEMPLATE.md",
    ROOT / "PRD.md",
    ROOT / "SDS.md",
    ROOT / "IMPLEMENTATION_PLAN.md",
]

REQUIRED_KEYWORDS = {
    "PRD.md": [
        "login",
        "jwt",
        "onboarding",
        "area do usuario",
        "historico",
        "relatorio",
        "docker compose up --build",
        "treinar o modelo",
        "testes",
        "validacao",
    ],
    "SDS.md": [
        "postgresql",
        "trainer",
        "refresh token",
        "healthcheck",
        "service_completed_successfully",
        "frontend",
        "analyses",
        "reports",
        "testes",
        "validacao",
    ],
    "IMPLEMENTATION_PLAN.md": [
        "fase 0",
        "fase 1",
        "fase 2",
        "fase 3",
        "fase 4",
        "fase 5",
        "fase 6",
        "fase 7",
        "fase 8",
        "fase 9",
        "fase 10",
        "fase 11",
        "fase 12",
        "docker compose up --build",
        "relatorio final de homologacao",
    ],
    "HOME.md": [
        "index",
        "home",
        "onboarding",
        "prd.md",
        "sds.md",
        "implementation_plan.md",
    ],
    "INDEX.md": [
        "legacy/flask-web/index.html",
        "legacy/flask-web/home.html",
        "legacy/flask-web/app.py",
        "legacy/flask-web/database.py",
        "backend/app/main.py",
        "frontend",
        "nova index",
        "nova home",
    ],
    "FRONTEND_PARTNER_GUIDE.md": [
        "frontend",
        "nova index",
        "nova home",
        "onboarding",
        "historico",
        "relatorios",
        "testes",
        "reports",
    ],
    "PHASE0_DECISIONS.md": [
        "taxonomia",
        "30 classes",
        "suspensa",
        "frontend oficial",
        "reaproveitamento",
        "dataset",
    ],
    "DATASET_REMEDIATION.md": [
        "dataset",
        "residuos",
        "howa",
        "taco",
        "zerowaste",
        "trashnet",
        "remediacao",
    ],
    "TEST_STRATEGY.md": [
        "unitario",
        "integracao",
        "e2e",
        "smoke",
        "auth",
        "onboarding",
        "analise",
        "relatorios",
    ],
    "PHASE_REPORT_TEMPLATE.md": [
        "testes unitarios executados",
        "testes de integracao executados",
        "testes e2e executados",
        "smoke tests executados",
        "decisao de aceite",
    ],
}

REQUIRED_URLS = [
    "https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/",
    "https://docs.docker.com/compose/how-tos/startup-order/",
    "https://docs.docker.com/reference/cli/docker/compose/up/",
    "https://docs.ultralytics.com/",
    "https://www.iuii.ua.es/datasets/howa/index.html",
    "https://zenodo.org/records/3354286",
    "https://ai.bu.edu/zerowaste/",
    "https://github.com/garythung/trashnet",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def assert_file_exists(path: Path, errors: list[str]) -> None:
    if not path.exists():
        errors.append(f"Arquivo obrigatorio ausente: {path.relative_to(ROOT)}")


def assert_keywords(path: Path, content: str, errors: list[str]) -> None:
    for keyword in REQUIRED_KEYWORDS.get(path.name, []):
        if keyword.lower() not in content.lower():
            errors.append(
                f"{path.name} nao contem o termo obrigatorio: {keyword!r}"
            )


def assert_urls(documents: dict[str, str], errors: list[str]) -> None:
    corpus = "\n".join(documents.values())
    for url in REQUIRED_URLS:
        if url not in corpus:
            errors.append(f"Referencia oficial ausente na documentacao: {url}")


def assert_headings(path: Path, content: str, errors: list[str]) -> None:
    headings = re.findall(r"^##\s+.+$", content, flags=re.MULTILINE)
    if len(headings) < 3:
        errors.append(f"{path.name} possui poucas secoes de nivel 2.")


def assert_plan_order(content: str, errors: list[str]) -> None:
    expected = [f"## {i}. Fase {i - 4}" for i in range(4, 17)]
    for heading in expected:
        if heading not in content:
            errors.append(f"Plano sem heading esperado: {heading}")


def assert_reports_dir(errors: list[str]) -> None:
    reports_dir = ROOT / "docs" / "reports"
    if not reports_dir.exists():
        errors.append("Diretorio obrigatorio ausente: docs/reports")


def main() -> int:
    errors: list[str] = []
    documents: dict[str, str] = {}

    for file_path in REQUIRED_FILES:
        assert_file_exists(file_path, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    for file_path in REQUIRED_FILES:
        content = read_text(file_path)
        documents[file_path.name] = content
        assert_headings(file_path, content, errors)
        assert_keywords(file_path, content, errors)

    assert_urls(documents, errors)
    assert_plan_order(documents["IMPLEMENTATION_PLAN.md"], errors)
    assert_reports_dir(errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: documentacao validada com sucesso.")
    for file_path in REQUIRED_FILES:
        print(f"- {file_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
