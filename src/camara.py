from __future__ import annotations

import cv2
import numpy as np


class ControladorCamara:

    def __init__(self, indice_camara: int = 0) -> None:
        self.indice_camara = indice_camara
        self._captura: cv2.VideoCapture | None = None

    @property
    def esta_activa(self) -> bool:
        return self._captura is not None and self._captura.isOpened()

    def iniciar(self) -> bool:
        if self.esta_activa:
            return True

        self._captura = cv2.VideoCapture(self.indice_camara)
        return self.esta_activa

    def leer_frame_rgb(self) -> np.ndarray | None:
        if not self.esta_activa:
            return None

        assert self._captura is not None
        lectura_correcta, frame_bgr = self._captura.read()
        if not lectura_correcta:
            return None

        return cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

    def detener(self) -> None:
        if self._captura is not None:
            self._captura.release()
            self._captura = None
