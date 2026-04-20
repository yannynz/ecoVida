#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.session import bootstrap_database, open_connection


INITIAL_MIGRATION = "0001_initial_schema.sql"


def run_phase02_acceptance() -> list[str]:
    errors: list[str] = []

    with tempfile.TemporaryDirectory(prefix="ecovida-phase02-acceptance-") as temp_dir:
        database_path = Path(temp_dir) / "acceptance.db"
        database_url = f"sqlite:///{database_path}"

        first_bootstrap = bootstrap_database(database_url)
        second_bootstrap = bootstrap_database(database_url)

        if first_bootstrap != [INITIAL_MIGRATION]:
            errors.append(f"Primeira execucao de migracao inesperada: {first_bootstrap}")
        if second_bootstrap:
            errors.append(f"Segunda execucao deveria ser idempotente, mas aplicou: {second_bootstrap}")

        with open_connection(database_url) as connection:
            user_id = connection.execute(
                """
                INSERT INTO users (email, password_hash, full_name, is_active)
                VALUES (?, ?, ?, 1)
                """,
                ("phase02@eco.local", "hash-placeholder", "Phase 02 User"),
            ).lastrowid

            connection.execute(
                "UPDATE users SET full_name = ? WHERE id = ?",
                ("Phase 02 Updated User", user_id),
            )

            refresh_token_id = connection.execute(
                """
                INSERT INTO refresh_tokens (user_id, token_hash, expires_at)
                VALUES (?, ?, ?)
                """,
                (user_id, "refresh-token-hash", "2030-01-01T00:00:00Z"),
            ).lastrowid

            connection.execute(
                """
                INSERT INTO user_onboarding (user_id, completed, completed_at, version)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, 1, "2030-01-01T00:10:00Z", "v1"),
            )

            analysis_id = connection.execute(
                """
                INSERT INTO analyses (
                    user_id,
                    source_type,
                    source_image_path,
                    annotated_image_path,
                    counts_json,
                    detections_json,
                    model_version
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    "upload",
                    "storage/uploads/input.jpg",
                    "storage/annotated/output.jpg",
                    '{"plastico": 1}',
                    '[{"label": "plastico", "conf": 0.93}]',
                    "phase02-test-model",
                ),
            ).lastrowid

            report_id = connection.execute(
                """
                INSERT INTO reports (analysis_id, report_path, format)
                VALUES (?, ?, ?)
                """,
                (analysis_id, "storage/reports/report-1.json", "json"),
            ).lastrowid
            connection.commit()

            user_row = connection.execute(
                "SELECT full_name FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            if not user_row or user_row["full_name"] != "Phase 02 Updated User":
                errors.append("Falha no CRUD minimo da tabela users.")

            relation_counts = {
                "refresh_tokens": connection.execute(
                    "SELECT COUNT(*) AS total FROM refresh_tokens WHERE user_id = ?",
                    (user_id,),
                ).fetchone()["total"],
                "user_onboarding": connection.execute(
                    "SELECT COUNT(*) AS total FROM user_onboarding WHERE user_id = ?",
                    (user_id,),
                ).fetchone()["total"],
                "analyses": connection.execute(
                    "SELECT COUNT(*) AS total FROM analyses WHERE user_id = ?",
                    (user_id,),
                ).fetchone()["total"],
                "reports": connection.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM reports
                    WHERE analysis_id = ?
                    """,
                    (analysis_id,),
                ).fetchone()["total"],
            }

            if relation_counts != {
                "refresh_tokens": 1,
                "user_onboarding": 1,
                "analyses": 1,
                "reports": 1,
            }:
                errors.append(f"Relacionamentos minimos nao persistidos corretamente: {relation_counts}")

            connection.execute("DELETE FROM users WHERE id = ?", (user_id,))
            connection.commit()

            cascade_counts = {
                "refresh_tokens": connection.execute(
                    "SELECT COUNT(*) AS total FROM refresh_tokens WHERE id = ?",
                    (refresh_token_id,),
                ).fetchone()["total"],
                "analyses": connection.execute(
                    "SELECT COUNT(*) AS total FROM analyses WHERE id = ?",
                    (analysis_id,),
                ).fetchone()["total"],
                "reports": connection.execute(
                    "SELECT COUNT(*) AS total FROM reports WHERE id = ?",
                    (report_id,),
                ).fetchone()["total"],
            }
            if cascade_counts != {"refresh_tokens": 0, "analyses": 0, "reports": 0}:
                errors.append(f"Cascade delete nao funcionou como esperado: {cascade_counts}")

    return errors


def main() -> int:
    errors = run_phase02_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 2 validado com sucesso.")
    print("- migracao inicial aplicada")
    print("- reexecucao idempotente confirmada")
    print("- CRUD minimo confirmado")
    print("- cascade delete confirmado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
