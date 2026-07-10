from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


@dataclass(frozen=True)
class TemaVisual:
    fondo_base: str = "#e7f4f8"
    fondo_panel: str = "#1f2328"
    fondo_panel_secundario: str = "#22262b"
    fondo_imagen: str = "#000000"
    texto: str = "#ffffff"
    texto_suave: str = "#cfd6df"
    texto_oscuro: str = "#2a2d33"
    texto_placeholder: str = "#777f8c"
    acento_cian: str = "#7ee4ef"
    acento_azul: str = "#5b83ef"
    acento_morado: str = "#7968ff"
    borde_cian: str = "#86edf4"
    borde_azul: str = "#5988f5"
    peligro_inicio: str = "#ff7a85"
    peligro_fin: str = "#ed1d24"
    exito: str = "#4ade80"
    advertencia: str = "#fbbf24"
    peligro: str = "#ef4444"


TEMA = TemaVisual()


def _hex_a_rgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return tuple(int(color[i : i + 2], 16) for i in (0, 2, 4))


def _mezclar(color_a: str, color_b: str, t: float) -> tuple[int, int, int]:
    a = _hex_a_rgb(color_a)
    b = _hex_a_rgb(color_b)
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def obtener_fuente(tamano: int, negrita: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    posibles = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrita else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/seguisb.ttf" if negrita else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if negrita else "C:/Windows/Fonts/arial.ttf",
    ]
    for ruta in posibles:
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, tamano)
    return ImageFont.load_default()


def crear_fondo_interfaz(ancho: int, alto: int) -> Image.Image:
    fondo = Image.new("RGB", (ancho, alto), TEMA.fondo_base)
    dibujo = ImageDraw.Draw(fondo, "RGBA")

    for y in range(alto):
        t = y / max(alto - 1, 1)
        color = _mezclar("#eef7fb", "#d8edf4", t)
        dibujo.line((0, y, ancho, y), fill=(*color, 255))

    dibujo.polygon([(0, 0), (370, 0), (260, 205), (0, 260)], fill=(198, 235, 239, 185))
    dibujo.polygon([(105, 0), (500, 0), (615, 210), (300, 235)], fill=(236, 240, 249, 165))
    dibujo.polygon([(0, 335), (220, 295), (305, alto), (0, alto)], fill=(238, 244, 246, 170))
    dibujo.polygon([(870, 0), (ancho, 0), (ancho, 180), (1005, 270), (785, 210)], fill=(214, 232, 251, 170))
    dibujo.polygon([(790, 410), (ancho, 290), (ancho, alto), (880, alto)], fill=(226, 251, 255, 185))
    dibujo.ellipse((755, -130, 1090, 230), fill=(236, 241, 255, 210))
    dibujo.ellipse((830, 370, 1190, 760), fill=(213, 250, 255, 190))
    dibujo.ellipse((-180, 365, 260, 770), fill=(229, 246, 250, 180))

    for x in range(-alto, ancho + alto, 94):
        dibujo.line((x, 0, x + alto, alto), fill=(24, 38, 54, 42), width=3)
        dibujo.line((x + 22, 0, x + alto + 22, alto), fill=(24, 38, 54, 22), width=2)
    for x in range(0, ancho + alto, 150):
        dibujo.line((x, 0, x - alto, alto), fill=(24, 38, 54, 20), width=2)

    return fondo.filter(ImageFilter.GaussianBlur(0.15))


def crear_rectangulo_redondeado(
    ancho: int,
    alto: int,
    color: str,
    radio: int,
    borde: str | None = None,
    grosor_borde: int = 1,
    sombra: bool = False,
) -> Image.Image:
    margen = 18 if sombra else 0
    imagen = Image.new("RGBA", (ancho + margen * 2, alto + margen * 2), (0, 0, 0, 0))

    if sombra:
        capa_sombra = Image.new("RGBA", imagen.size, (0, 0, 0, 0))
        d_sombra = ImageDraw.Draw(capa_sombra, "RGBA")
        d_sombra.rounded_rectangle(
            (margen + 4, margen + 7, margen + ancho - 1 + 4, margen + alto - 1 + 7),
            radius=radio,
            fill=(0, 0, 0, 85),
        )
        capa_sombra = capa_sombra.filter(ImageFilter.GaussianBlur(9))
        imagen.alpha_composite(capa_sombra)

    dibujo = ImageDraw.Draw(imagen, "RGBA")
    caja = (margen, margen, margen + ancho - 1, margen + alto - 1)
    dibujo.rounded_rectangle(caja, radius=radio, fill=_hex_a_rgb(color) + (255,))
    if borde:
        dibujo.rounded_rectangle(caja, radius=radio, outline=_hex_a_rgb(borde) + (255,), width=grosor_borde)
    return imagen


def crear_boton_redondeado(
    ancho: int,
    alto: int,
    color_inicio: str,
    color_fin: str,
    radio: int = 14,
    borde: str | None = None,
    relleno: bool = True,
) -> Image.Image:
    imagen = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    dibujo = ImageDraw.Draw(imagen, "RGBA")

    if relleno:
        degradado = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
        d_grad = ImageDraw.Draw(degradado)
        for x in range(ancho):
            t = x / max(ancho - 1, 1)
            color = _mezclar(color_inicio, color_fin, t)
            d_grad.line((x, 0, x, alto), fill=(*color, 255))

        mascara = Image.new("L", (ancho, alto), 0)
        d_mascara = ImageDraw.Draw(mascara)
        d_mascara.rounded_rectangle((0, 0, ancho - 1, alto - 1), radius=radio, fill=255)
        imagen.alpha_composite(degradado)
        imagen.putalpha(mascara)

        brillo = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
        d_brillo = ImageDraw.Draw(brillo, "RGBA")
        d_brillo.polygon([(30, alto), (62, alto), (112, 0), (80, 0)], fill=(255, 255, 255, 42))
        d_brillo.polygon([(150, alto), (164, alto), (214, 0), (200, 0)], fill=(255, 255, 255, 24))
        imagen.alpha_composite(brillo)
    else:
        dibujo.rounded_rectangle((1, 1, ancho - 2, alto - 2), radius=radio, fill=_hex_a_rgb(color_inicio) + (255,))

    if borde:
        dibujo = ImageDraw.Draw(imagen, "RGBA")
        dibujo.rounded_rectangle((0, 0, ancho - 1, alto - 1), radius=radio, outline=_hex_a_rgb(borde) + (255,), width=2)
    return imagen


def crear_selector_redondeado(ancho: int, alto: int, activo: bool = False) -> Image.Image:
    imagen = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    degradado = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d_grad = ImageDraw.Draw(degradado)
    for x in range(ancho):
        t = x / max(ancho - 1, 1)
        color = _mezclar("#ffffff", "#eef6ff" if activo else "#f7fbff", t)
        d_grad.line((x, 0, x, alto), fill=(*color, 255))

    mascara = Image.new("L", (ancho, alto), 0)
    d_mascara = ImageDraw.Draw(mascara)
    d_mascara.rounded_rectangle((0, 0, ancho - 1, alto - 1), radius=11, fill=255)
    imagen.alpha_composite(degradado)
    imagen.putalpha(mascara)

    dibujo = ImageDraw.Draw(imagen, "RGBA")
    borde = _hex_a_rgb(TEMA.borde_cian if activo else TEMA.borde_azul)
    dibujo.rounded_rectangle((0, 0, ancho - 1, alto - 1), radius=11, outline=(*borde, 255), width=2)
    dibujo.line((ancho - 42, 7, ancho - 42, alto - 8), fill=(90, 130, 190, 70), width=1)
    return imagen
