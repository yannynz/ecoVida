# utils.py
import base64

import cv2
import numpy as np

try:
    from core.taxonomy import canonicalize_material_label, resolve_material_color
except ImportError:  # pragma: no cover - fallback for package imports in tests
    from .core.taxonomy import canonicalize_material_label, resolve_material_color


def resolve_label_color(label: str) -> tuple[int, int, int]:
    return resolve_material_color(label)

def encode_image_to_base64(image_bgr: np.ndarray) -> str:
    ok, buf = cv2.imencode(".jpg", image_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
    if not ok: raise RuntimeError("Falha ao codificar imagem em JPEG.")
    return "data:image/jpeg;base64," + base64.b64encode(buf).decode("utf-8")

def draw_boxes(image_bgr: np.ndarray, detections, class_names=None) -> np.ndarray:
    """
    Aceita:
      - lista de dicts [{'label','conf','bbox'}]  (nosso Detector)
      - results[0] do YOLO (tem .boxes)
    """
    img = image_bgr.copy()

    # Caso lista de dicts
    if isinstance(detections, (list, tuple)):
        for det in detections:
            bbox = det.get("bbox") or det.get("xyxy")
            if not bbox or len(bbox) != 4:
                continue
            x1, y1, x2, y2 = map(int, bbox)
            label = canonicalize_material_label(str(det.get("label", "unknown")))
            conf = float(det.get("conf", 0.0))
            color = resolve_label_color(label)

            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            text = f"{label} {conf:.2f}"
            (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
            cv2.rectangle(img, (x1, y1 - th - 8), (x1 + tw + 6, y1), color, -1)
            cv2.putText(
                img,
                text,
                (x1 + 3, y1 - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 0, 0) if sum(color) > 380 else (255, 255, 255),
                2,
                cv2.LINE_AA,
            )
        return img

    # Caso Results do YOLO (fallback)
    if hasattr(detections, "boxes"):
        boxes = detections.boxes
        for i in range(len(boxes)):
            x1, y1, x2, y2 = map(int, boxes.xyxy[i].cpu().numpy().astype(int))
            cls_id = int(boxes.cls[i].item())
            conf = float(boxes.conf[i].item())
            label_raw = (
                class_names.get(cls_id, str(cls_id))
                if isinstance(class_names, dict)
                else (class_names[cls_id] if class_names else str(cls_id))
            )
            label = canonicalize_material_label(str(label_raw))
            color = resolve_label_color(label)

            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            text = f"{label} {conf:.2f}"
            (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
            cv2.rectangle(img, (x1, y1 - th - 8), (x1 + tw + 6, y1), color, -1)
            cv2.putText(
                img,
                text,
                (x1 + 3, y1 - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 0, 0) if sum(color) > 380 else (255, 255, 255),
                2,
                cv2.LINE_AA,
            )
        return img

    raise TypeError("Formato de 'detections' não suportado em draw_boxes().")
