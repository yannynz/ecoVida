#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request
import uuid
import zlib


DEFAULT_API_BASE_URL = os.environ.get("ECOVIDA_API_BASE_URL", "http://127.0.0.1:8000")
DEFAULT_WEB_BASE_URL = os.environ.get("ECOVIDA_WEB_BASE_URL", "http://127.0.0.1:8080")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def build_unique_email(prefix: str = "phase12") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}@eco.local"


def build_sample_png_bytes(*, width: int = 64, height: int = 64) -> bytes:
    if width <= 0 or height <= 0:
        raise ValueError("width e height devem ser positivos.")

    row = b"\x00" + (b"\x30\x8a\x46" * width)
    raw = row * height

    def chunk(chunk_type: bytes, data: bytes) -> bytes:
        return (
            len(data).to_bytes(4, "big")
            + chunk_type
            + data
            + zlib.crc32(chunk_type + data).to_bytes(4, "big")
        )

    ihdr = (
        width.to_bytes(4, "big")
        + height.to_bytes(4, "big")
        + b"\x08"
        + b"\x02"
        + b"\x00"
        + b"\x00"
        + b"\x00"
    )
    idat = zlib.compress(raw, level=9)
    return PNG_SIGNATURE + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def build_multipart_body(
    *,
    fields: dict[str, str],
    file_field: str,
    file_name: str,
    content_type: str,
    payload: bytes,
    boundary: str | None = None,
) -> tuple[str, bytes]:
    boundary = boundary or f"----EcoVidaBoundary{uuid.uuid4().hex}"
    parts: list[bytes] = []

    for name, value in fields.items():
        parts.extend(
            [
                f"--{boundary}\r\n".encode("utf-8"),
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"),
                value.encode("utf-8"),
                b"\r\n",
            ]
        )

    parts.extend(
        [
            f"--{boundary}\r\n".encode("utf-8"),
            f'Content-Disposition: form-data; name="{file_field}"; filename="{file_name}"\r\n'.encode("utf-8"),
            f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"),
            payload,
            b"\r\n",
            f"--{boundary}--\r\n".encode("utf-8"),
        ]
    )

    return boundary, b"".join(parts)


def wait_for_url(url: str, *, timeout_seconds: int = 120, step_seconds: float = 2.0) -> None:
    deadline = time.time() + timeout_seconds
    last_error = "sem resposta"
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                if 200 <= response.status < 300:
                    return
                last_error = f"status {response.status}"
        except Exception as exc:  # pragma: no cover - depende do ambiente externo
            last_error = str(exc)
        time.sleep(step_seconds)
    raise RuntimeError(f"Timeout aguardando {url}: {last_error}")


def request_bytes(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
) -> tuple[int, dict[str, str], bytes]:
    request = urllib.request.Request(url, data=body, method=method)
    for key, value in (headers or {}).items():
        request.add_header(key, value)

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, dict(response.headers.items()), response.read()
    except urllib.error.HTTPError as exc:
        payload = exc.read()
        message = payload.decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} em {method} {url}: {message}") from exc


def request_json(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    payload: dict[str, object] | None = None,
) -> dict[str, object]:
    body = None
    merged_headers = dict(headers or {})
    if payload is not None:
        body = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        merged_headers.setdefault("Content-Type", "application/json")

    _, _, response_body = request_bytes(method, url, headers=merged_headers, body=body)
    return json.loads(response_body.decode("utf-8"))


def save_state(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=True, indent=2), encoding="utf-8")


def load_state(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_authorization(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def run_create(*, state_file: Path, api_base_url: str, web_base_url: str) -> None:
    wait_for_url(f"{api_base_url}/health")
    wait_for_url(f"{web_base_url}/")

    password = "123456"
    name = "Phase 12 User"
    email = build_unique_email()

    register_response = request_json(
        "POST",
        f"{api_base_url}/auth/register",
        payload={"nome": name, "email": email, "senha": password},
    )

    login_response = request_json(
        "POST",
        f"{api_base_url}/auth/login",
        payload={"email": email, "senha": password},
    )
    access_token = str(login_response["access_token"])
    refresh_token = str(login_response["refresh_token"])

    me_response = request_json(
        "GET",
        f"{api_base_url}/auth/me",
        headers=build_authorization(access_token),
    )

    onboarding_before = request_json(
        "GET",
        f"{api_base_url}/users/me/onboarding",
        headers=build_authorization(access_token),
    )
    onboarding_after = request_json(
        "POST",
        f"{api_base_url}/users/me/onboarding/complete",
        headers=build_authorization(access_token),
        payload={"versao": "v1"},
    )

    image_bytes = build_sample_png_bytes()
    boundary, multipart_body = build_multipart_body(
        fields={"source_type": "upload"},
        file_field="file",
        file_name="phase12-sample.png",
        content_type="image/png",
        payload=image_bytes,
    )
    status, _, created_body = request_bytes(
        "POST",
        f"{api_base_url}/analyses",
        headers={
            **build_authorization(access_token),
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        body=multipart_body,
    )
    if status != 200:
        raise RuntimeError(f"Falha inesperada em POST /analyses: status {status}")
    analysis_created = json.loads(created_body.decode("utf-8"))

    analysis_id = int(analysis_created["analise"]["id"])

    analyses_list = request_json(
        "GET",
        f"{api_base_url}/analyses",
        headers=build_authorization(access_token),
    )
    analysis_detail = request_json(
        "GET",
        f"{api_base_url}/analyses/{analysis_id}",
        headers=build_authorization(access_token),
    )

    _, report_headers, report_bytes = request_bytes(
        "GET",
        f"{api_base_url}/analyses/{analysis_id}/report",
        headers=build_authorization(access_token),
    )
    if not report_bytes.startswith(b"%PDF"):
        raise RuntimeError("O relatorio retornado nao comeca com a assinatura PDF.")

    logout_response = request_json(
        "POST",
        f"{api_base_url}/auth/logout",
        payload={"refresh_token": refresh_token},
    )

    state = {
        "api_base_url": api_base_url,
        "web_base_url": web_base_url,
        "email": email,
        "password": password,
        "user_id": me_response["usuario"]["id"],
        "analysis_id": analysis_id,
        "report_size": len(report_bytes),
        "created_counts": analysis_created["analise"]["counts"],
        "created_source_type": analysis_created["analise"]["source_type"],
        "report_content_type": report_headers.get("Content-Type", ""),
    }
    save_state(state_file, state)

    if onboarding_before["onboarding"]["mostrar_tutorial"] is not True:
        raise RuntimeError("O onboarding inicial nao veio marcado como pendente.")
    if onboarding_after["onboarding"]["mostrar_tutorial"] is not False:
        raise RuntimeError("O onboarding nao foi concluido corretamente.")
    if not analyses_list["analises"]:
        raise RuntimeError("O historico retornou vazio apos a criacao da analise.")
    if int(analysis_detail["analise"]["id"]) != analysis_id:
        raise RuntimeError("O detalhe da analise nao retornou o id esperado.")
    if logout_response["mensagem"] != "Logout OK":
        raise RuntimeError("Logout nao retornou a mensagem esperada.")

    print("OK: homologacao fase 12 criada com sucesso.")
    print(f"- usuario: {email}")
    print(f"- analysis_id: {analysis_id}")
    print(f"- report_size: {len(report_bytes)}")
    print(f"- state_file: {state_file}")


def run_verify(*, state_file: Path, api_base_url: str, web_base_url: str) -> None:
    wait_for_url(f"{api_base_url}/health")
    wait_for_url(f"{web_base_url}/")

    state = load_state(state_file)
    email = str(state["email"])
    password = str(state["password"])
    analysis_id = int(state["analysis_id"])
    report_size = int(state["report_size"])

    login_response = request_json(
        "POST",
        f"{api_base_url}/auth/login",
        payload={"email": email, "senha": password},
    )
    access_token = str(login_response["access_token"])
    refresh_token = str(login_response["refresh_token"])

    onboarding_state = request_json(
        "GET",
        f"{api_base_url}/users/me/onboarding",
        headers=build_authorization(access_token),
    )
    analyses_list = request_json(
        "GET",
        f"{api_base_url}/analyses",
        headers=build_authorization(access_token),
    )
    analysis_detail = request_json(
        "GET",
        f"{api_base_url}/analyses/{analysis_id}",
        headers=build_authorization(access_token),
    )
    _, _, report_bytes = request_bytes(
        "GET",
        f"{api_base_url}/analyses/{analysis_id}/report",
        headers=build_authorization(access_token),
    )
    logout_response = request_json(
        "POST",
        f"{api_base_url}/auth/logout",
        payload={"refresh_token": refresh_token},
    )

    if onboarding_state["onboarding"]["mostrar_tutorial"] is not False:
        raise RuntimeError("O onboarding nao persistiu como concluido apos reinicio.")
    if analysis_id not in [int(item["id"]) for item in analyses_list["analises"]]:
        raise RuntimeError("A analise criada nao apareceu no historico apos reinicio.")
    if int(analysis_detail["analise"]["id"]) != analysis_id:
        raise RuntimeError("O detalhe da analise nao persistiu apos reinicio.")
    if not report_bytes.startswith(b"%PDF"):
        raise RuntimeError("O relatorio persistido nao retornou PDF valido.")
    if len(report_bytes) != report_size:
        raise RuntimeError("O tamanho do relatorio mudou apos reinicio da stack.")
    if logout_response["mensagem"] != "Logout OK":
        raise RuntimeError("Logout de verificacao nao retornou a mensagem esperada.")

    print("OK: persistencia da homologacao fase 12 validada com sucesso.")
    print(f"- usuario: {email}")
    print(f"- analysis_id: {analysis_id}")
    print(f"- report_size: {len(report_bytes)}")
    print(f"- state_file: {state_file}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Executa a homologacao ao vivo da fase 12 sobre a stack ja subida.")
    parser.add_argument("mode", choices=("create", "verify"))
    parser.add_argument(
        "--state-file",
        required=True,
        help="Arquivo JSON usado para transportar o estado entre a rodada create e a rodada verify.",
    )
    parser.add_argument("--api-base-url", default=DEFAULT_API_BASE_URL)
    parser.add_argument("--web-base-url", default=DEFAULT_WEB_BASE_URL)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    state_file = Path(args.state_file).resolve()

    try:
        if args.mode == "create":
            run_create(
                state_file=state_file,
                api_base_url=args.api_base_url.rstrip("/"),
                web_base_url=args.web_base_url.rstrip("/"),
            )
        else:
            run_verify(
                state_file=state_file,
                api_base_url=args.api_base_url.rstrip("/"),
                web_base_url=args.web_base_url.rstrip("/"),
            )
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
