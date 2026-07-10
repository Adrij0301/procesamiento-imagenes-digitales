from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np


def leer_imagen_rgb(ruta: str | Path) -> np.ndarray:
    ruta = Path(ruta)
    datos = np.fromfile(ruta, dtype=np.uint8)
    imagen_bgr = cv2.imdecode(datos, cv2.IMREAD_COLOR)

    if imagen_bgr is None:
        raise ValueError(f"No se pudo cargar la imagen: {ruta}")

    return cv2.cvtColor(imagen_bgr, cv2.COLOR_BGR2RGB)


def guardar_imagen_rgb(ruta: str | Path, imagen_rgb: np.ndarray) -> None:
    ruta = Path(ruta)
    sufijo = ruta.suffix.lower() or ".png"
    extension = ".jpg" if sufijo in {".jpg", ".jpeg"} else ".png"

    imagen_bgr = cv2.cvtColor(imagen_rgb, cv2.COLOR_RGB2BGR)
    correcto, buffer = cv2.imencode(extension, imagen_bgr)

    if not correcto:
        raise ValueError(f"No se pudo codificar la imagen como {extension}.")

    buffer.tofile(ruta)
