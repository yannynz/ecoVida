# main.py
from pathlib import Path
import traceback, os, cv2, numpy as np
from fastapi import FastAPI, File, Header, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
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
from api.routes.users import serialize_onboarding, serialize_profile
from core.config import load_auth_settings
from db.session import bootstrap_database
from model import Detector
from schemas.onboarding import CompleteOnboardingInput
from schemas.auth import LoginInput as LoginSchema
from schemas.auth import RegisterInput as RegisterSchema
from schemas.user import UpdateProfileInput
from services.auth_service import (
    AuthService,
    DuplicateEmailError,
    InvalidAccessTokenError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)
from services.onboarding_service import (
    InvalidProfileError,
    OnboardingService,
    UserProfileNotFoundError,
)
from utils import draw_boxes, encode_image_to_base64

app = FastAPI(title='ECO Vida - Inference API')
SETTINGS = load_auth_settings()
DATABASE_URL = SETTINGS.database_url
auth_service = AuthService(settings=SETTINGS, database_url=DATABASE_URL)
onboarding_service = OnboardingService(database_url=DATABASE_URL)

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

detector = Detector(model_path=model_path, conf=0.20)  # pode ajustar p/ 0.15 se precisar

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


@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Envie um arquivo de imagem (jpg/png).")

        contents = await file.read()
        np_arr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail="Não foi possível ler a imagem.")

        # YOLO -> lista de detecções
        results = detector.predict(img)

        # contagens por classe
        counts = {}
        for d in results:
            lbl = d["label"]
            counts[lbl] = counts.get(lbl, 0) + 1

        # imagem anotada (cores CONAMA)
        annotated = draw_boxes(img, results, detector.names)
        annotated_b64 = encode_image_to_base64(annotated)

        return JSONResponse({
            "counts": counts,                        # ex.: {"plastico":3, "vidro":1, ...}
            "detections": results,                   # lista com label/conf/bbox
            "annotated_image_base64": annotated_b64  # data:image/jpeg;base64,...
        })

    except HTTPException:
        raise
    except Exception as e:
        print("======== ERRO NO /detect ========")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Falha no /detect: {str(e)}")
