# main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from model import Detector
from utils import draw_boxes, encode_image_to_base64
import traceback, os, cv2, numpy as np

app = FastAPI(title='ECO Vida - Inference API')

# CORS habilitado para o seu front
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://127.0.0.1:5500", "http://localhost:5500"],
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
