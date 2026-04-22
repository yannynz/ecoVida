#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent


def run_phase05_acceptance() -> list[str]:
    errors: list[str] = []

    router_source = (ROOT / "frontend" / "src" / "app" / "router.jsx").read_text(encoding="utf-8")
    providers_source = (ROOT / "frontend" / "src" / "app" / "providers.jsx").read_text(encoding="utf-8")
    history_source = (ROOT / "frontend" / "src" / "pages" / "HistoryPage.jsx").read_text(encoding="utf-8")
    details_source = (ROOT / "frontend" / "src" / "pages" / "AnalysisDetailsPage.jsx").read_text(encoding="utf-8")
    http_source = (ROOT / "frontend" / "src" / "services" / "http.js").read_text(encoding="utf-8")
    dockerfile_source = (ROOT / "frontend" / "Dockerfile").read_text(encoding="utf-8")
    package_data = json.loads((ROOT / "frontend" / "package.json").read_text(encoding="utf-8"))

    if "react-router-dom" not in package_data.get("dependencies", {}):
        errors.append("Dependencia react-router-dom ausente do frontend.")
    if 'path="/history/:analysisId"' not in router_source:
        errors.append("A rota de detalhe da analise nao foi configurada.")
    if "hydrateAuthenticatedArea" not in providers_source:
        errors.append("O bootstrap da area autenticada nao esta centralizado no provider.")
    if "refreshAccessToken" not in http_source:
        errors.append("A renovacao automatica do token nao foi implementada no client HTTP.")
    if "navigate(`/history/${item.id}`)" not in history_source:
        errors.append("O historico nao encaminha para a rota dedicada de detalhe.")
    if "downloadAnalysisReport" not in details_source:
        errors.append("A tela de detalhe nao oferece download do relatorio.")
    if "npm ci" not in dockerfile_source or "nginx" not in dockerfile_source.lower():
        errors.append("O Dockerfile do frontend nao contempla build e runtime estatico.")

    return errors


def main() -> int:
    errors = run_phase05_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 05 validado com sucesso.")
    print("- provider de auth consolidado")
    print("- rota de detalhe da analise confirmada")
    print("- Dockerfile do frontend confirmado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
