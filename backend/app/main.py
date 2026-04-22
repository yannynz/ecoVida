# main.py
from pathlib import Path
import traceback, os
import cv2
from fastapi import FastAPI, File, Form, Header, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import numpy as np
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parents[2]
ULTRALYTICS_CONFIG_DIR = ROOT_DIR / "storage" / "ultralytics"
ULTRALYTICS_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(ULTRALYTICS_CONFIG_DIR))

from api.deps import AuthorizationError, get_current_user_from_header
from api.routes.auth import (
    serialize_auth_session,
    serialize_logout_response,
    serialize_me_response,
    serialize_register_response,
)
from api.routes.analyses import (
    serialize_analysis_created,
    serialize_analysis_list,
    serialize_analysis_response,
)
from api.routes.users import serialize_onboarding, serialize_profile
from core.config import load_auth_settings
from db.session import bootstrap_database
from model import Detector
from schemas.analysis import AnalysisCreateInput
from schemas.onboarding import CompleteOnboardingInput
from schemas.auth import LoginInput as LoginSchema
from schemas.auth import RegisterInput as RegisterSchema
from schemas.user import UpdateProfileInput
from services.analysis_service import (
    AnalysisNotFoundError,
    AnalysisService,
    InvalidAnalysisInputError,
)
from services.auth_service import (
    AuthService,
    DuplicateEmailError,
    InvalidAccessTokenError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)
from services.file_storage_service import FileStorageService
from services.model_service import ModelService
from services.onboarding_service import (
    InvalidProfileError,
    OnboardingService,
    UserProfileNotFoundError,
)
from services.report_service import ReportNotFoundError, ReportService
from utils import encode_image_to_base64

app = FastAPI(title='ECO Vida - Inference API')
SETTINGS = load_auth_settings()
DATABASE_URL = SETTINGS.database_url
auth_service = AuthService(settings=SETTINGS, database_url=DATABASE_URL)
onboarding_service = OnboardingService(database_url=DATABASE_URL)
MODEL_CONFIDENCE = float(os.environ.get("MODEL_CONFIDENCE", "0.12"))

class LoginPayload(BaseModel):
    email: str
    senha: str


class CadastroPayload(LoginPayload):
    nome: str


class RefreshPayload(BaseModel):
    refresh_token: str


class LogoutPayload(BaseModel):
    refresh_token: str


class ProfilePayload(BaseModel):
    nome: str


class CompleteOnboardingPayload(BaseModel):
    versao: str = "v1"


@app.on_event("startup")
def startup():
    bootstrap_database(DATABASE_URL)

# CORS habilitado para o seu front
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

trained_model_path = ROOT_DIR / "storage" / "models" / "ecovida-material-v1" / "weights" / "best.pt"
legacy_model_path = ROOT_DIR / "backend" / "models" / "best.pt"
fallback_model_path = Path(__file__).resolve().parent / "yolov8n.pt"

if trained_model_path.exists():
    model_path = str(trained_model_path)
elif legacy_model_path.exists():
    model_path = str(legacy_model_path)
else:
    model_path = str(fallback_model_path)

detector = Detector(model_path=model_path, conf=MODEL_CONFIDENCE)
file_storage_service = FileStorageService()
model_service = ModelService(detector=detector, model_path=model_path)
analysis_service = AnalysisService(
    database_url=DATABASE_URL,
    model_service=model_service,
    file_storage_service=file_storage_service,
)
report_service = ReportService(database_url=DATABASE_URL)

@app.get("/health")
async def health():
    # mostra 10 primeiros nomes só para não ficar gigante
    names = detector.names
    if isinstance(names, dict):
        names_preview = {k: names[k] for k in list(names)[:10]}
    else:
        names_preview = names[:10]
    return {
        "status": "ok",
        "model_path": model_path,
        "model_version": Path(model_path).name,
        "model_loaded": detector.model is not None,
        "names_preview": names_preview,
        "num_classes": len(names) if hasattr(names, "__len__") else "?"
    }


@app.post("/auth/register")
@app.post("/cadastro")
async def cadastro(payload: CadastroPayload):
    try:
        user = auth_service.register_user(
            RegisterSchema(
                full_name=payload.nome,
                email=payload.email,
                password=payload.senha,
            )
        )
        return serialize_register_response(user)
    except DuplicateEmailError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/auth/login")
@app.post("/login")
async def login(payload: LoginPayload):
    try:
        session = auth_service.login_user(
            LoginSchema(
                email=payload.email,
                password=payload.senha,
            )
        )
        return serialize_auth_session(session, "Login OK")
    except InvalidCredentialsError as exc:
        raise HTTPException(status_code=401, detail=str(exc))


@app.post("/auth/refresh")
async def refresh_session(payload: RefreshPayload):
    try:
        session = auth_service.refresh_session(payload.refresh_token)
        return serialize_auth_session(session, "Refresh OK")
    except InvalidRefreshTokenError as exc:
        raise HTTPException(status_code=401, detail=str(exc))


@app.post("/auth/logout")
async def logout(payload: LogoutPayload):
    try:
        auth_service.logout(payload.refresh_token)
        return serialize_logout_response()
    except InvalidRefreshTokenError as exc:
        raise HTTPException(status_code=401, detail=str(exc))


@app.get("/auth/me")
async def auth_me(authorization: str | None = Header(default=None, alias="Authorization")):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        return serialize_me_response(user)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))


@app.get("/users/me/profile")
async def get_my_profile(authorization: str | None = Header(default=None, alias="Authorization")):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        profile = onboarding_service.get_profile(user.id)
        return serialize_profile(profile)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except UserProfileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.patch("/users/me/profile")
async def update_my_profile(
    payload: ProfilePayload,
    authorization: str | None = Header(default=None, alias="Authorization"),
):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        profile = onboarding_service.update_profile(
            user.id,
            UpdateProfileInput(full_name=payload.nome),
        )
        return serialize_profile(profile)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except InvalidProfileError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except UserProfileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/users/me/onboarding")
async def get_my_onboarding(authorization: str | None = Header(default=None, alias="Authorization")):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        onboarding_state = onboarding_service.get_onboarding_state(user.id)
        return serialize_onboarding(onboarding_state)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except UserProfileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/users/me/onboarding/complete")
async def complete_my_onboarding(
    payload: CompleteOnboardingPayload,
    authorization: str | None = Header(default=None, alias="Authorization"),
):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        onboarding_state = onboarding_service.complete_onboarding(
            user.id,
            CompleteOnboardingInput(version=payload.versao),
        )
        return serialize_onboarding(onboarding_state)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except UserProfileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/analyses")
async def create_analysis(
    file: UploadFile = File(...),
    source_type: str = Form("upload"),
    authorization: str | None = Header(default=None, alias="Authorization"),
):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        payload = await file.read()
        analysis = analysis_service.create_analysis(
            AnalysisCreateInput(
                user_id=user.id,
                source_type=source_type,
                file_name=file.filename or "photo.jpg",
                content_type=file.content_type,
                payload=payload,
            )
        )
        return serialize_analysis_created(analysis)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except InvalidAnalysisInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/analyses")
async def list_my_analyses(authorization: str | None = Header(default=None, alias="Authorization")):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        analyses = analysis_service.list_analyses(user.id)
        return serialize_analysis_list(analyses)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))


@app.get("/analyses/{analysis_id}")
async def get_my_analysis(
    analysis_id: int,
    authorization: str | None = Header(default=None, alias="Authorization"),
):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        analysis = analysis_service.get_analysis(user.id, analysis_id)
        return serialize_analysis_response(analysis)
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except AnalysisNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/analyses/{analysis_id}/report")
async def download_my_analysis_report(
    analysis_id: int,
    authorization: str | None = Header(default=None, alias="Authorization"),
):
    try:
        user = get_current_user_from_header(auth_service, authorization)
        report = report_service.get_or_create_report(user.id, analysis_id)
        report_path = Path(report.report_path)
        absolute_report_path = report_path if report_path.is_absolute() else ROOT_DIR / report.report_path
        if not absolute_report_path.is_file():
            raise ReportNotFoundError("Arquivo de relatorio nao encontrado.")
        return FileResponse(
            absolute_report_path,
            media_type=report.mime_type,
            filename=report.file_name,
        )
    except (AuthorizationError, InvalidAccessTokenError) as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except ReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Envie um arquivo de imagem (jpg/png).")

        payload = await file.read()
        np_arr = np.frombuffer(payload, np.uint8)
        image_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if image_bgr is None:
            raise InvalidAnalysisInputError("Nao foi possivel ler a imagem enviada.")

        inference = model_service.analyze_image(image_bgr)

        return {
            "counts": inference.counts,
            "detections": [
                {"label": item.label, "conf": item.conf, "bbox": list(item.bbox)}
                for item in inference.detections
            ],
            "annotated_image_base64": encode_image_to_base64(inference.annotated_image_bgr),
        }

    except HTTPException:
        raise
    except InvalidAnalysisInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as e:
        print("======== ERRO NO /detect ========")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Falha no /detect: {str(e)}")
