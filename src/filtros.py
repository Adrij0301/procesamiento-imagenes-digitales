from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import cv2
import numpy as np

Imagen = np.ndarray
FuncionFiltro = Callable[[Imagen], "ResultadoFiltro"]


@dataclass(frozen=True)
class ResultadoFiltro:

    imagen: Imagen
    mensaje: str = "Filtro aplicado correctamente."


@dataclass(frozen=True)
class OpcionFiltro:

    nombre: str
    descripcion: str
    funcion: FuncionFiltro


@dataclass(frozen=True)
class MonedaDetectada:

    centro_x: int
    centro_y: int
    radio: float
    area: float
    tipo: str = "Desconocida"


class ProcesadorFiltrosImagen:

    FILTRO_PREDETERMINADO = "Mostrar imagen original"

    @classmethod
    def obtener_opciones(cls) -> list[OpcionFiltro]:
        return [
            OpcionFiltro(
                "Mostrar imagen original",
                "Restaura la imagen de entrada sin aplicar cambios. Útil para comparar el resultado con la imagen base.",
                cls.mostrar_imagen_original,
            ),
            OpcionFiltro(
                "Copiar imagen",
                "Crea una copia exacta de la imagen actual. Sirve como operación básica de transferencia.",
                cls.copiar_imagen,
            ),
            OpcionFiltro(
                "Inversa imagen",
                "Invierte cada canal de color: los tonos claros se vuelven oscuros y los oscuros se vuelven claros.",
                cls.invertir_imagen,
            ),
            OpcionFiltro(
                "Umbral imagen",
                "Convierte la imagen a blanco y negro usando un umbral fijo de intensidad.",
                cls.umbral_binario,
            ),
            OpcionFiltro(
                "Umbral invertido imagen",
                "Aplica el mismo umbral fijo, pero invierte la salida blanco/negro.",
                cls.umbral_binario_invertido,
            ),
            OpcionFiltro(
                "Umbral intervalo imagen",
                "Conserva en blanco los píxeles cuya intensidad cae dentro de un rango definido.",
                cls.umbral_por_intervalo,
            ),
            OpcionFiltro(
                "Umbral intervalo invertido imagen",
                "Marca en blanco los píxeles fuera del rango de intensidad seleccionado.",
                cls.umbral_por_intervalo_invertido,
            ),
            OpcionFiltro(
                "Umbral escala grises",
                "Convierte a escala de grises y separa la imagen en dos niveles mediante umbral.",
                cls.umbral_en_escala_grises,
            ),
            OpcionFiltro(
                "Umbral escala grises invertida",
                "Versión invertida del umbral aplicado sobre escala de grises.",
                cls.umbral_en_escala_grises_invertido,
            ),
            OpcionFiltro(
                "Extensión de contraste",
                "Expande el rango tonal de la imagen para resaltar zonas con bajo contraste.",
                cls.extension_de_contraste,
            ),
            OpcionFiltro(
                "Reducción de niveles de gris",
                "Disminuye la cantidad de tonos disponibles, creando un efecto de posterización controlada.",
                cls.reduccion_niveles_gris,
            ),
            OpcionFiltro(
                "Convolución",
                "Aplica una máscara de convolución que enfatiza detalles y transiciones de intensidad.",
                cls.convolucion_enfoque,
            ),
            OpcionFiltro(
                "Suavizado",
                "Reduce ruido y variaciones bruscas con un desenfoque gaussiano.",
                cls.suavizado_gaussiano,
            ),
            OpcionFiltro(
                "Realce",
                "Aumenta la nitidez de bordes y detalles finos mediante un kernel de realce.",
                cls.realce_detalles,
            ),
            OpcionFiltro(
                "Detección de bordes",
                "Localiza bordes importantes con el algoritmo de Canny.",
                cls.deteccion_bordes_canny,
            ),
            OpcionFiltro(
                "Filtrado morfológico",
                "Aplica apertura morfológica para eliminar pequeñas imperfecciones o ruido aislado.",
                cls.filtrado_morfologico,
            ),
            OpcionFiltro(
                "Traslación",
                "Desplaza la imagen horizontal y verticalmente conservando el tamaño del lienzo.",
                cls.traslacion,
            ),
            OpcionFiltro(
                "Rotación",
                "Rota la imagen 45 grados alrededor de su centro.",
                cls.rotacion,
            ),
            OpcionFiltro(
                "Escalado",
                "Aumenta la imagen al 150% usando interpolación cúbica.",
                cls.escalado,
            ),
            OpcionFiltro(
                "Umbral binario",
                "Umbral clásico: píxeles mayores al valor límite pasan a blanco, el resto a negro.",
                cls.umbral_binario,
            ),
            OpcionFiltro(
                "Umbral binario invertido",
                "Umbral clásico invertido: los píxeles menores al valor límite pasan a blanco.",
                cls.umbral_binario_invertido,
            ),
            OpcionFiltro(
                "Truncar umbral",
                "Limita los valores superiores al umbral sin convertir toda la imagen a blanco y negro.",
                cls.truncar_umbral,
            ),
            OpcionFiltro(
                "Ajustar a cero",
                "Envía a negro los valores menores al umbral y conserva los valores superiores.",
                cls.ajustar_a_cero,
            ),
            OpcionFiltro(
                "Ajustar a cero invertido",
                "Conserva los valores bajos y envía a negro los valores superiores al umbral.",
                cls.ajustar_a_cero_invertido,
            ),
            OpcionFiltro(
                "Umbralización de Otsu",
                "Calcula automáticamente el umbral óptimo a partir del histograma de la imagen.",
                cls.umbralizacion_otsu,
            ),
            OpcionFiltro(
                "Umbralización adaptativa media",
                "Calcula umbrales locales usando el promedio de cada vecindad de píxeles.",
                cls.umbralizacion_adaptativa_media,
            ),
            OpcionFiltro(
                "Umbralización adaptativa gaussiana",
                "Calcula umbrales locales ponderando los vecinos cercanos con una distribución gaussiana.",
                cls.umbralizacion_adaptativa_gaussiana,
            ),
            OpcionFiltro(
                "Modelos de color",
                "Genera una visualización de la imagen en el modelo HSV: tono, saturación y valor.",
                cls.modelos_de_color_hsv,
            ),
            OpcionFiltro(
                "Segmentación por color",
                "Aísla zonas rojizas usando rangos HSV. Es útil para mostrar segmentación por máscaras.",
                cls.segmentacion_por_color,
            ),
            OpcionFiltro(
                "Reconocer monedas",
                "Detecta monedas por forma circular, compara tamaños relativos y clasifica $1, $2, $5 y $10.",
                cls.reconocer_monedas,
            ),
        ]

    @classmethod
    def obtener_nombres_filtros(cls) -> list[str]:
        return [opcion.nombre for opcion in cls.obtener_opciones()]

    @classmethod
    def obtener_descripciones(cls) -> dict[str, str]:
        return {opcion.nombre: opcion.descripcion for opcion in cls.obtener_opciones()}

    @classmethod
    def aplicar(cls, nombre_filtro: str, imagen: Imagen) -> ResultadoFiltro:
        if imagen is None:
            raise ValueError("No hay imagen para procesar.")

        filtros = {opcion.nombre: opcion for opcion in cls.obtener_opciones()}
        if nombre_filtro not in filtros:
            raise ValueError(f"Filtro no reconocido: {nombre_filtro}")

        imagen_rgb = cls._normalizar_rgb_uint8(imagen)
        resultado = filtros[nombre_filtro].funcion(imagen_rgb.copy())
        return ResultadoFiltro(cls._normalizar_rgb_uint8(resultado.imagen), resultado.mensaje)

    @staticmethod
    def _normalizar_rgb_uint8(imagen: Imagen) -> Imagen:
        if imagen.ndim == 2:
            imagen = cv2.cvtColor(imagen, cv2.COLOR_GRAY2RGB)
        elif imagen.ndim == 3 and imagen.shape[2] == 4:
            imagen = cv2.cvtColor(imagen, cv2.COLOR_RGBA2RGB)

        if imagen.dtype != np.uint8:
            imagen = np.clip(imagen, 0, 255).astype(np.uint8)

        return imagen

    @staticmethod
    def _escala_grises(imagen: Imagen) -> Imagen:
        return cv2.cvtColor(imagen, cv2.COLOR_RGB2GRAY)

    @staticmethod
    def _gris_a_rgb(imagen_gris: Imagen) -> Imagen:
        return cv2.cvtColor(imagen_gris, cv2.COLOR_GRAY2RGB)

    @staticmethod
    def mostrar_imagen_original(imagen: Imagen) -> ResultadoFiltro:
        return ResultadoFiltro(imagen, "Imagen original restaurada.")

    @staticmethod
    def copiar_imagen(imagen: Imagen) -> ResultadoFiltro:
        return ResultadoFiltro(imagen.copy(), "Imagen copiada correctamente.")

    @staticmethod
    def invertir_imagen(imagen: Imagen) -> ResultadoFiltro:
        return ResultadoFiltro(cv2.bitwise_not(imagen), "Imagen invertida correctamente.")

    @classmethod
    def umbral_binario(cls, imagen: Imagen) -> ResultadoFiltro:
        _, umbral = cv2.threshold(cls._escala_grises(imagen), 127, 255, cv2.THRESH_BINARY)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), "Umbral binario aplicado con valor 127.")

    @classmethod
    def umbral_binario_invertido(cls, imagen: Imagen) -> ResultadoFiltro:
        _, umbral = cv2.threshold(cls._escala_grises(imagen), 127, 255, cv2.THRESH_BINARY_INV)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), "Umbral binario invertido aplicado con valor 127.")

    @classmethod
    def umbral_por_intervalo(cls, imagen: Imagen) -> ResultadoFiltro:
        gris = cls._escala_grises(imagen)
        mascara = cv2.inRange(gris, 60, 200)
        return ResultadoFiltro(cls._gris_a_rgb(mascara), "Umbral por intervalo aplicado: valores entre 60 y 200.")

    @classmethod
    def umbral_por_intervalo_invertido(cls, imagen: Imagen) -> ResultadoFiltro:
        gris = cls._escala_grises(imagen)
        mascara = cv2.bitwise_not(cv2.inRange(gris, 60, 200))
        return ResultadoFiltro(cls._gris_a_rgb(mascara), "Umbral por intervalo invertido aplicado: fuera de 60 a 200.")

    @classmethod
    def umbral_en_escala_grises(cls, imagen: Imagen) -> ResultadoFiltro:
        return cls.umbral_binario(imagen)

    @classmethod
    def umbral_en_escala_grises_invertido(cls, imagen: Imagen) -> ResultadoFiltro:
        return cls.umbral_binario_invertido(imagen)

    @classmethod
    def extension_de_contraste(cls, imagen: Imagen) -> ResultadoFiltro:
        gris = cls._escala_grises(imagen)
        minimo = float(np.min(gris))
        maximo = float(np.max(gris))

        if maximo <= minimo:
            return ResultadoFiltro(imagen, "No se aplicó extensión: la imagen no tiene rango tonal suficiente.")

        alpha = 255.0 / (maximo - minimo)
        beta = -minimo * alpha
        estirada = cv2.convertScaleAbs(imagen, alpha=alpha, beta=beta)
        return ResultadoFiltro(estirada, "Extensión de contraste aplicada correctamente.")

    @classmethod
    def reduccion_niveles_gris(cls, imagen: Imagen) -> ResultadoFiltro:
        gris = cls._escala_grises(imagen)
        niveles = 16
        factor = 256 // niveles
        reducida = (gris // factor) * factor
        return ResultadoFiltro(cls._gris_a_rgb(reducida.astype(np.uint8)), f"Reducción aplicada a {niveles} niveles de gris.")

    @staticmethod
    def convolucion_enfoque(imagen: Imagen) -> ResultadoFiltro:
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        filtrada = cv2.filter2D(imagen, -1, kernel)
        return ResultadoFiltro(filtrada, "Convolución de enfoque aplicada.")

    @staticmethod
    def suavizado_gaussiano(imagen: Imagen) -> ResultadoFiltro:
        suavizada = cv2.GaussianBlur(imagen, (15, 15), 0)
        return ResultadoFiltro(suavizada, "Suavizado gaussiano aplicado.")

    @staticmethod
    def realce_detalles(imagen: Imagen) -> ResultadoFiltro:
        kernel = np.array([[0, -1, 0], [-1, 9, -1], [0, -1, 0]], dtype=np.float32)
        realzada = cv2.filter2D(imagen, -1, kernel)
        return ResultadoFiltro(realzada, "Realce de bordes y detalles aplicado.")

    @classmethod
    def deteccion_bordes_canny(cls, imagen: Imagen) -> ResultadoFiltro:
        gris = cls._escala_grises(imagen)
        gris = cv2.GaussianBlur(gris, (5, 5), 0)
        bordes = cv2.Canny(gris, 60, 160)
        return ResultadoFiltro(cls._gris_a_rgb(bordes), "Bordes detectados con Canny.")

    @staticmethod
    def filtrado_morfologico(imagen: Imagen) -> ResultadoFiltro:
        kernel = np.ones((5, 5), dtype=np.uint8)
        filtrada = cv2.morphologyEx(imagen, cv2.MORPH_OPEN, kernel)
        return ResultadoFiltro(filtrada, "Apertura morfológica aplicada.")

    @staticmethod
    def traslacion(imagen: Imagen) -> ResultadoFiltro:
        alto, ancho = imagen.shape[:2]
        matriz = np.float32([[1, 0, 100], [0, 1, 50]])
        trasladada = cv2.warpAffine(imagen, matriz, (ancho, alto), borderMode=cv2.BORDER_REFLECT)
        return ResultadoFiltro(trasladada, "Traslación aplicada: x=100, y=50.")

    @staticmethod
    def rotacion(imagen: Imagen) -> ResultadoFiltro:
        alto, ancho = imagen.shape[:2]
        matriz = cv2.getRotationMatrix2D((ancho / 2, alto / 2), 45, 1)
        rotada = cv2.warpAffine(imagen, matriz, (ancho, alto), borderMode=cv2.BORDER_REFLECT)
        return ResultadoFiltro(rotada, "Rotación aplicada: 45 grados.")

    @staticmethod
    def escalado(imagen: Imagen) -> ResultadoFiltro:
        escalada = cv2.resize(imagen, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
        return ResultadoFiltro(escalada, "Escalado aplicado al 150%.")

    @classmethod
    def truncar_umbral(cls, imagen: Imagen) -> ResultadoFiltro:
        _, umbral = cv2.threshold(cls._escala_grises(imagen), 127, 255, cv2.THRESH_TRUNC)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), "Umbral truncado aplicado con valor 127.")

    @classmethod
    def ajustar_a_cero(cls, imagen: Imagen) -> ResultadoFiltro:
        _, umbral = cv2.threshold(cls._escala_grises(imagen), 127, 255, cv2.THRESH_TOZERO)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), "Ajuste a cero aplicado con valor 127.")

    @classmethod
    def ajustar_a_cero_invertido(cls, imagen: Imagen) -> ResultadoFiltro:
        _, umbral = cv2.threshold(cls._escala_grises(imagen), 127, 255, cv2.THRESH_TOZERO_INV)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), "Ajuste a cero invertido aplicado con valor 127.")

    @classmethod
    def umbralizacion_otsu(cls, imagen: Imagen) -> ResultadoFiltro:
        valor, umbral = cv2.threshold(cls._escala_grises(imagen), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), f"Umbralización de Otsu aplicada. Umbral calculado: {valor:.2f}.")

    @classmethod
    def umbralizacion_adaptativa_media(cls, imagen: Imagen) -> ResultadoFiltro:
        gris = cls._escala_grises(imagen)
        umbral = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 4)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), "Umbralización adaptativa por media aplicada.")

    @classmethod
    def umbralizacion_adaptativa_gaussiana(cls, imagen: Imagen) -> ResultadoFiltro:
        gris = cls._escala_grises(imagen)
        umbral = cv2.adaptiveThreshold(gris, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 4)
        return ResultadoFiltro(cls._gris_a_rgb(umbral), "Umbralización adaptativa gaussiana aplicada.")

    @staticmethod
    def modelos_de_color_hsv(imagen: Imagen) -> ResultadoFiltro:
        hsv = cv2.cvtColor(imagen, cv2.COLOR_RGB2HSV)
        tono = cv2.normalize(hsv[:, :, 0], None, 0, 255, cv2.NORM_MINMAX)
        saturacion = hsv[:, :, 1]
        valor = hsv[:, :, 2]
        visualizacion = cv2.merge([tono, saturacion, valor])
        return ResultadoFiltro(visualizacion, "Visualización de canales HSV generada.")

    @staticmethod
    def segmentacion_por_color(imagen: Imagen) -> ResultadoFiltro:
        hsv = cv2.cvtColor(imagen, cv2.COLOR_RGB2HSV)
        rojo_bajo_1 = np.array([0, 80, 50], dtype=np.uint8)
        rojo_alto_1 = np.array([12, 255, 255], dtype=np.uint8)
        rojo_bajo_2 = np.array([168, 80, 50], dtype=np.uint8)
        rojo_alto_2 = np.array([180, 255, 255], dtype=np.uint8)

        mascara_1 = cv2.inRange(hsv, rojo_bajo_1, rojo_alto_1)
        mascara_2 = cv2.inRange(hsv, rojo_bajo_2, rojo_alto_2)
        mascara = cv2.bitwise_or(mascara_1, mascara_2)
        mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        segmentada = cv2.bitwise_and(imagen, imagen, mask=mascara)
        return ResultadoFiltro(segmentada, "Segmentación por color rojo aplicada.")

    @classmethod
    def reconocer_monedas(cls, imagen: Imagen) -> ResultadoFiltro:
        imagen_trabajo = imagen.copy()
        alto_original, ancho_original = imagen_trabajo.shape[:2]
        escala = 1.0
        ancho_maximo = 1000

        if ancho_original > ancho_maximo:
            escala = ancho_maximo / ancho_original
            imagen_trabajo = cv2.resize(imagen_trabajo, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)

        monedas = cls._detectar_circulos_monedas(imagen_trabajo)
        if not monedas:
            return ResultadoFiltro(imagen, "No se detectaron monedas. Usa fondo contrastante y monedas separadas.")

        monedas = cls._clasificar_monedas_por_tamano(monedas)
        salida = imagen.copy()
        conteo = {"$1": 0, "$2": 0, "$5": 0, "$10": 0, "Desconocida": 0}

        for moneda in monedas:
            centro_x = int(moneda.centro_x / escala)
            centro_y = int(moneda.centro_y / escala)
            radio = max(2, int(moneda.radio / escala))
            tipo = moneda.tipo
            conteo[tipo] = conteo.get(tipo, 0) + 1

            cv2.circle(salida, (centro_x, centro_y), radio, (56, 189, 248), 3, cv2.LINE_AA)
            cv2.circle(salida, (centro_x, centro_y), 4, (255, 255, 255), -1, cv2.LINE_AA)

            texto = tipo
            (texto_ancho, texto_alto), _ = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, 0.72, 2)
            texto_x = max(8, centro_x - texto_ancho // 2)
            texto_y = min(salida.shape[0] - 8, centro_y + radio + texto_alto + 10)
            cv2.putText(salida, texto, (texto_x + 2, texto_y + 2), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (5, 10, 25), 4, cv2.LINE_AA)
            cv2.putText(salida, texto, (texto_x, texto_y), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)

        total = sum(conteo.values())
        mensaje = (
            f"Monedas detectadas: {total} | "
            f"$1: {conteo['$1']} · $2: {conteo['$2']} · "
            f"$5: {conteo['$5']} · $10: {conteo['$10']}"
        )
        return ResultadoFiltro(salida, mensaje)

    @classmethod
    def _detectar_circulos_monedas(cls, imagen: Imagen) -> list[MonedaDetectada]:
        gris = cls._escala_grises(imagen)
        gris = cv2.GaussianBlur(gris, (9, 9), 0)


        bordes = cv2.Canny(gris, 35, 130)
        kernel = np.ones((5, 5), dtype=np.uint8)
        bordes = cv2.morphologyEx(bordes, cv2.MORPH_CLOSE, kernel, iterations=2)
        contornos, _ = cv2.findContours(bordes, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        alto, ancho = gris.shape[:2]
        area_minima = max(900, alto * ancho * 0.003)
        area_maxima = alto * ancho * 0.35
        monedas: list[MonedaDetectada] = []

        for contorno in contornos:
            area = cv2.contourArea(contorno)
            if not (area_minima <= area <= area_maxima):
                continue

            perimetro = cv2.arcLength(contorno, True)
            if perimetro <= 0:
                continue

            circularidad = 4 * np.pi * area / (perimetro * perimetro)
            if circularidad < 0.62:
                continue

            (x, y), radio = cv2.minEnclosingCircle(contorno)
            area_circulo = np.pi * radio * radio
            if area_circulo <= 0:
                continue

            cobertura = area / area_circulo
            if cobertura < 0.55:
                continue

            monedas.append(MonedaDetectada(int(x), int(y), float(radio), float(area)))

        monedas = cls._eliminar_detecciones_duplicadas(monedas)
        if monedas:
            return monedas


        circulos = cv2.HoughCircles(
            gris,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=max(35, min(alto, ancho) // 6),
            param1=100,
            param2=26,
            minRadius=max(12, min(alto, ancho) // 18),
            maxRadius=max(30, min(alto, ancho) // 2),
        )

        if circulos is None:
            return []

        for x, y, radio in np.round(circulos[0, :]).astype(int):
            area = np.pi * radio * radio
            monedas.append(MonedaDetectada(int(x), int(y), float(radio), float(area)))

        return cls._eliminar_detecciones_duplicadas(monedas)

    @staticmethod
    def _eliminar_detecciones_duplicadas(monedas: list[MonedaDetectada]) -> list[MonedaDetectada]:
        monedas_ordenadas = sorted(monedas, key=lambda item: item.radio, reverse=True)
        filtradas: list[MonedaDetectada] = []

        for moneda in monedas_ordenadas:
            es_duplicada = False
            for existente in filtradas:
                distancia = np.hypot(moneda.centro_x - existente.centro_x, moneda.centro_y - existente.centro_y)
                if distancia < min(moneda.radio, existente.radio) * 0.55:
                    es_duplicada = True
                    break
            if not es_duplicada:
                filtradas.append(moneda)

        return sorted(filtradas, key=lambda item: item.centro_x)

    @staticmethod
    def _clasificar_monedas_por_tamano(monedas: list[MonedaDetectada]) -> list[MonedaDetectada]:
        if not monedas:
            return []


        if len(monedas) == 4:
            tipos_por_tamano = ["$10", "$5", "$2", "$1"]
            ordenadas = sorted(monedas, key=lambda item: item.radio, reverse=True)
            clasificadas = [
                MonedaDetectada(moneda.centro_x, moneda.centro_y, moneda.radio, moneda.area, tipos_por_tamano[indice])
                for indice, moneda in enumerate(ordenadas)
            ]
            return sorted(clasificadas, key=lambda item: item.centro_x)

        radio_maximo = max(moneda.radio for moneda in monedas)
        clasificadas = []
        for moneda in monedas:
            proporcion = moneda.radio / radio_maximo if radio_maximo else 0
            if proporcion >= 0.92:
                tipo = "$10"
            elif proporcion >= 0.82:
                tipo = "$5"
            elif proporcion >= 0.72:
                tipo = "$2"
            elif proporcion >= 0.58:
                tipo = "$1"
            else:
                tipo = "Desconocida"

            clasificadas.append(MonedaDetectada(moneda.centro_x, moneda.centro_y, moneda.radio, moneda.area, tipo))

        return sorted(clasificadas, key=lambda item: item.centro_x)
