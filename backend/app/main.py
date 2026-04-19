# main.py
from pathlib import Path
import sqlite3
import traceback, os, cv2, numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parents[2]
DB_PATH = ROOT_DIR / "storage" / "usuarios.db"
ULTRALYTICS_CONFIG_DIR = ROOT_DIR / "storage" / "ultralytics"
ULTRALYTICS_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(ULTRALYTICS_CONFIG_DIR))

from model import Detector
from utils import draw_boxes, encode_image_to_base64

app = FastAPI(title='ECO Vida - Inference API')

class LoginPayload(BaseModel):
    email: str
    senha: str


class CadastroPayload(LoginPayload):
    nome: str


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL
            )
        """)


@app.on_event("startup")
def startup():
    init_database()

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

# tenta carregar models/best.pt; se não existir, usa yolov8n.pt
best_path = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "models", "best.pt"))
model_path = best_path if os.path.exists(best_path) else "yolov8n.pt"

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


@app.post("/cadastro")
async def cadastro(payload: CadastroPayload):
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)",
                (payload.nome, payload.email, payload.senha),
            )

        return {"mensagem": "Usuario cadastrado com sucesso"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email ja cadastrado")


@app.post("/login")
async def login(payload: LoginPayload):
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT id, nome, email FROM usuarios WHERE email = ? AND senha = ?",
            (payload.email, payload.senha),
        )
        usuario = cursor.fetchone()

    if not usuario:
        raise HTTPException(status_code=401, detail="Credenciais invalidas")

    return {
        "mensagem": "Login OK",
        "usuario": {
            "id": usuario[0],
            "nome": usuario[1],
            "email": usuario[2],
        },
    }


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
