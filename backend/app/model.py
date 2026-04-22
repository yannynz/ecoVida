# model.py
from ultralytics import YOLO
import numpy as np

class Detector:
    def __init__(self, model_path: str = "yolov8n.pt", conf: float = 0.25):
        """
        model_path: caminho do .pt
        conf: limiar de confianca usado na inferencia
        """
        self.model = YOLO(model_path)
        self.names = self.model.names
        self.conf = conf

    def predict(self, image_bgr: np.ndarray, *, conf: float | None = None):
        """
        Recebe imagem BGR (OpenCV) e retorna lista de detecções:
        [{'label': 'plastico', 'conf': 0.87, 'bbox': [x1,y1,x2,y2]}, ...]
        """
        res = self.model.predict(source=image_bgr, conf=self.conf if conf is None else conf, verbose=False)[0]

        out = []
        boxes = res.boxes
        for i in range(len(boxes)):
            xyxy = boxes.xyxy[i].cpu().numpy().astype(int).tolist()
            cls_id = int(boxes.cls[i].item())
            conf   = float(boxes.conf[i].item())
            label  = self.names.get(cls_id, str(cls_id)).lower()
            out.append({
                "label": label,
                "conf":  round(conf, 4),
                "bbox":  [int(xyxy[0]), int(xyxy[1]), int(xyxy[2]), int(xyxy[3])]
            })
        return out
