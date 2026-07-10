from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from PIL import Image, ImageDraw, ImageTk

from tema import TEMA, crear_boton_redondeado, crear_rectangulo_redondeado, crear_selector_redondeado, obtener_fuente


def _imagen_pil_desde_array(imagen) -> Image.Image:
    return Image.fromarray(imagen).convert("RGB")


def _redimensionar_conteniendo(imagen: Image.Image, ancho: int, alto: int) -> Image.Image:
    copia = imagen.copy()
    copia.thumbnail((ancho, alto), Image.LANCZOS)
    return copia


def _redimensionar_cubriendo(imagen: Image.Image, ancho: int, alto: int) -> Image.Image:
    factor = max(ancho / imagen.width, alto / imagen.height)
    nuevo_tamano = (max(1, int(imagen.width * factor)), max(1, int(imagen.height * factor)))
    redimensionada = imagen.resize(nuevo_tamano, Image.LANCZOS)
    izquierda = (redimensionada.width - ancho) // 2
    superior = (redimensionada.height - alto) // 2
    return redimensionada.crop((izquierda, superior, izquierda + ancho, superior + alto))


class PanelImagenAjustable(tk.Label):
    def __init__(self, master: tk.Misc, ancho: int, alto: int, radio: int = 12) -> None:
        super().__init__(master, bd=0, highlightthickness=0, bg=TEMA.fondo_base)
        self.ancho = ancho
        self.alto = alto
        self.radio = radio
        self._foto_actual: ImageTk.PhotoImage | None = None
        self.limpiar()

    @property
    def tamano_vista(self) -> tuple[int, int]:
        return self.ancho, self.alto

    def limpiar(self) -> None:
        lienzo = self._crear_lienzo_base()
        self._actualizar_foto(lienzo)

    def mostrar_imagen(self, imagen, modo: str = "contener") -> None:
        imagen_pil = _imagen_pil_desde_array(imagen)
        lienzo = self._crear_lienzo_base()

        if modo == "cubrir":
            vista = _redimensionar_cubriendo(imagen_pil, self.ancho, self.alto)
        else:
            vista = _redimensionar_conteniendo(imagen_pil, self.ancho, self.alto)

        x = (self.ancho - vista.width) // 2
        y = (self.alto - vista.height) // 2
        lienzo.alpha_composite(vista.convert("RGBA"), (x, y))
        mascara = self._crear_mascara_redondeada()
        lienzo.putalpha(mascara)
        self._actualizar_foto(lienzo)

    def _crear_lienzo_base(self) -> Image.Image:
        lienzo = Image.new("RGBA", (self.ancho, self.alto), (0, 0, 0, 0))
        dibujo = ImageDraw.Draw(lienzo, "RGBA")
        dibujo.rounded_rectangle((0, 0, self.ancho - 1, self.alto - 1), radius=self.radio, fill=(0, 0, 0, 255))
        return lienzo

    def _crear_mascara_redondeada(self) -> Image.Image:
        mascara = Image.new("L", (self.ancho, self.alto), 0)
        dibujo = ImageDraw.Draw(mascara)
        dibujo.rounded_rectangle((0, 0, self.ancho - 1, self.alto - 1), radius=self.radio, fill=255)
        return mascara

    def _actualizar_foto(self, imagen: Image.Image) -> None:
        self._foto_actual = ImageTk.PhotoImage(imagen)
        self.config(image=self._foto_actual)


class EtiquetaVerticalImagen(tk.Label):
    def __init__(self, master: tk.Misc, texto: str, ancho: int, alto: int) -> None:
        super().__init__(master, bd=0, highlightthickness=0, bg=TEMA.fondo_base)
        self.ancho = ancho
        self.alto = alto
        self._foto = ImageTk.PhotoImage(self._crear_imagen(texto))
        self.config(image=self._foto)

    def _crear_imagen(self, texto: str) -> Image.Image:
        imagen = crear_rectangulo_redondeado(self.ancho, self.alto, TEMA.fondo_panel, radio=14)
        dibujo = ImageDraw.Draw(imagen, "RGBA")
        fuente = obtener_fuente(22, negrita=True)
        texto_normal = texto.replace(" ", "\n")
        caja = dibujo.multiline_textbbox((0, 0), texto_normal, font=fuente, spacing=8, align="center")
        texto_ancho = int(caja[2] - caja[0])
        texto_alto = int(caja[3] - caja[1])
        ancho_capa = max(1, texto_ancho + 30)
        alto_capa = max(1, texto_alto + 30)
        capa_texto = Image.new("RGBA", (ancho_capa, alto_capa), (0, 0, 0, 0))
        d_texto = ImageDraw.Draw(capa_texto)
        d_texto.multiline_text((15, 15), texto_normal, font=fuente, fill=TEMA.texto, spacing=8, align="center")
        capa_texto = capa_texto.rotate(90, expand=True, resample=Image.Resampling.BICUBIC)
        x = (imagen.width - capa_texto.width) // 2
        y = (imagen.height - capa_texto.height) // 2
        imagen.alpha_composite(capa_texto, (x, y))
        return imagen


class PanelDerechoFigma(tk.Label):
    def __init__(self, master: tk.Misc, ancho: int, alto: int) -> None:
        super().__init__(master, bd=0, highlightthickness=0, bg=TEMA.fondo_base)
        imagen = crear_rectangulo_redondeado(ancho, alto, TEMA.fondo_panel, radio=16, sombra=False)
        self._foto = ImageTk.PhotoImage(imagen)
        self.config(image=self._foto)


class BotonFigma(tk.Canvas):
    def __init__(
        self,
        master: tk.Misc,
        texto: str,
        comando: Callable[[], None],
        variante: str = "principal",
        ancho: int = 289,
        alto: int = 47,
    ) -> None:
        super().__init__(master, width=ancho, height=alto, bd=0, highlightthickness=0, bg=TEMA.fondo_panel, cursor="hand2")
        self.texto = texto
        self.comando = comando
        self.variante = variante
        self.ancho = ancho
        self.alto = alto
        self._normal = self._crear_imagen(hover=False)
        self._hover = self._crear_imagen(hover=True)
        self._imagen_canvas = self.create_image(0, 0, anchor="nw", image=self._normal)
        self.create_text(ancho // 2, alto // 2, text=texto, fill=TEMA.texto, font=("Segoe UI Semibold", 10))
        self.bind("<Button-1>", lambda _evento: self.comando())
        self.bind("<Enter>", self._activar_hover)
        self.bind("<Leave>", self._desactivar_hover)

    def _crear_imagen(self, hover: bool) -> ImageTk.PhotoImage:
        if self.variante == "principal":
            inicio, fin = (TEMA.acento_azul, TEMA.acento_cian) if hover else (TEMA.acento_cian, TEMA.acento_azul)
            imagen = crear_boton_redondeado(self.ancho, self.alto, inicio, fin, radio=15, borde=TEMA.borde_azul)
        elif self.variante == "peligro":
            inicio, fin = (TEMA.peligro_fin, TEMA.peligro_inicio) if hover else (TEMA.peligro_inicio, TEMA.peligro_fin)
            imagen = crear_boton_redondeado(self.ancho, self.alto, inicio, fin, radio=14, borde="#ff6b6b")
        else:
            fondo = "#282b31" if hover else TEMA.fondo_panel_secundario
            borde = TEMA.borde_cian if self.variante == "secundario_cian" else TEMA.borde_azul
            imagen = crear_boton_redondeado(self.ancho, self.alto, fondo, fondo, radio=13, borde=borde, relleno=False)
        return ImageTk.PhotoImage(imagen)

    def _activar_hover(self, _evento=None) -> None:
        self.itemconfig(self._imagen_canvas, image=self._hover)

    def _desactivar_hover(self, _evento=None) -> None:
        self.itemconfig(self._imagen_canvas, image=self._normal)


class SelectorFiltroDesplegable(tk.Frame):
    PLACEHOLDER = "SELECCIONAR FILTRO"

    def __init__(
        self,
        master: tk.Misc,
        opciones: list[str],
        al_cambiar: Callable[[str], None],
        valor_inicial: str,
        ancho: int = 289,
        alto: int = 36,
    ) -> None:
        super().__init__(master, width=ancho, height=alto, bg=TEMA.fondo_panel)
        self.opciones = opciones
        self.al_cambiar = al_cambiar
        self.valor_actual = valor_inicial
        self.texto = tk.StringVar(value=self.PLACEHOLDER)
        self._configurar_estilo()
        self.combo = ttk.Combobox(
            self,
            textvariable=self.texto,
            values=self.opciones,
            state="readonly",
            style="Filtro.TCombobox",
            font=("Segoe UI", 8),
            height=10,
        )
        self.combo.place(x=0, y=0, width=ancho, height=alto)
        self.combo.bind("<<ComboboxSelected>>", self._seleccionar)

    def obtener(self) -> str:
        texto = self.texto.get().strip()
        if texto in self.opciones:
            self.valor_actual = texto
            return texto
        return self.valor_actual

    def seleccionar(self, nombre: str, notificar: bool = True) -> None:
        if nombre not in self.opciones:
            return
        self.valor_actual = nombre
        self.texto.set(nombre)
        if notificar:
            self.al_cambiar(nombre)

    def _configurar_estilo(self) -> None:
        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure(
            "Filtro.TCombobox",
            fieldbackground="#ffffff",
            background="#ffffff",
            foreground=TEMA.texto_oscuro,
            bordercolor="#ffffff",
            lightcolor="#ffffff",
            darkcolor="#ffffff",
            arrowcolor=TEMA.texto_oscuro,
            relief="flat",
            padding=(8, 2, 8, 2),
        )
        estilo.map(
            "Filtro.TCombobox",
            fieldbackground=[("readonly", "#ffffff")],
            foreground=[("readonly", TEMA.texto_oscuro)],
            selectbackground=[("readonly", "#ffffff")],
            selectforeground=[("readonly", TEMA.texto_oscuro)],
        )
        self.option_add("*TCombobox*Listbox.background", "#ffffff")
        self.option_add("*TCombobox*Listbox.foreground", TEMA.texto_oscuro)
        self.option_add("*TCombobox*Listbox.selectBackground", TEMA.acento_azul)
        self.option_add("*TCombobox*Listbox.selectForeground", TEMA.texto)
        self.option_add("*TCombobox*Listbox.font", ("Segoe UI", 9))

    def _seleccionar(self, _evento=None) -> None:
        valor = self.texto.get().strip()
        if valor in self.opciones:
            self.valor_actual = valor
            self.al_cambiar(valor)
