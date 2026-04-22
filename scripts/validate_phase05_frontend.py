#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent


def validate_phase05_frontend() -> list[str]:
    errors: list[str] = []

    required_files = (
        ROOT / "frontend" / "src" / "app" / "router.jsx",
        ROOT / "frontend" / "src" / "app" / "providers.jsx",
        ROOT / "frontend" / "src" / "services" / "http.js",
        ROOT / "frontend" / "src" / "services" / "auth.js",
        ROOT / "frontend" / "src" / "services" / "analyses.js",
        ROOT / "frontend" / "src" / "services" / "reports.js",
        ROOT / "frontend" / "src" / "pages" / "AnalysisDetailsPage.jsx",
        ROOT / "frontend" / "Dockerfile",
    )
    for path in required_files:
        if not path.is_file():
            errors.append(f"Arquivo obrigatorio ausente para a fase 5: {path.relative_to(ROOT)}")

    package_data = json.loads((ROOT / "frontend" / "package.json").read_text(encoding="utf-8"))
    dependencies = package_data.get("dependencies", {})
    if "react-router-dom" not in dependencies:
        errors.append("react-router-dom nao foi declarado em frontend/package.json.")

    router_source = (ROOT / "frontend" / "src" / "app" / "router.jsx").read_text(encoding="utf-8")
    for route_path in (
        'path="/login"',
        'path="/register"',
        'path="/onboarding"',
        'path="/dashboard"',
        'path="/upload"',
        'path="/camera"',
        'path="/history"',
        'path="/history/:analysisId"',
        'path="/profile"',
    ):
        if route_path not in router_source:
            errors.append(f"Rota ausente no router da fase 5: {route_path}")

    if 'Navigate to="/login"' not in router_source:
        errors.append("A rota raiz da SPA nao esta redirecionando para o fluxo publico.")

    for deprecated_path in (
        ROOT / "frontend" / "src" / "pages" / "HomePage.jsx",
        ROOT / "frontend" / "src" / "services" / "history.js",
    ):
        if deprecated_path.exists():
            errors.append(f"Arquivo legado ainda presente apos a consolidacao da fase 5: {deprecated_path.relative_to(ROOT)}")

    return errors


def main() -> int:
    errors = validate_phase05_frontend()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: fase 05 validada com sucesso.")
    print("- roteamento SPA consolidado")
    print("- split minimo dos clients de frontend consolidado")
    print("- Dockerfile proprio do frontend presente")
    return 0


if __name__ == "__main__":
    sys.exit(main())
