from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox

from PIL import ImageTk

from archivos import guardar_imagen_rgb, leer_imagen_rgb
from camara import ControladorCamara
from filtros import ProcesadorFiltrosImagen, ResultadoFiltro
from componentes import BotonFigma, EtiquetaVerticalImagen, PanelDerechoFigma, PanelImagenAjustable, SelectorFiltroDesplegable
from tema import TEMA, crear_fondo_interfaz


class AplicacionProcesamientoImagenes:
    ANCHO_VENTANA = 1174
    ALTO_VENTANA = 660
    RETARDO_CAMARA_MS = 30

    def __init__(self, raiz: tk.Tk) -> None:
        self.raiz = raiz
        self.raiz.title("Procesamiento de Imágenes Digitales | JAOC")
        self.raiz.geometry(f"{self.ANCHO_VENTANA}x{self.ALTO_VENTANA}")
        self.raiz.resizable(False, False)
        self.raiz.configure(bg=TEMA.fondo_base)

        self.imagen_original = None
        self.imagen_procesada = None
        self.ruta_actual: str | None = None
        self.mensaje_estado = ""
        self.controlador_camara = ControladorCamara()
        self.tarea_camara: str | None = None

        self.nombres_filtros = ProcesadorFiltrosImagen.obtener_nombres_filtros()
        self.filtro_actual = ProcesadorFiltrosImagen.FILTRO_PREDETERMINADO

        self._construir_interfaz()
        self._conectar_atajos()
        self._actualizar_estado("Carga una imagen o inicia la cámara para comenzar.")

    def _construir_interfaz(self) -> None:
        self._construir_fondo()
        self._construir_paneles_imagen()
        self._construir_panel_control()

    def _construir_fondo(self) -> None:
        fondo = crear_fondo_interfaz(self.ANCHO_VENTANA, self.ALTO_VENTANA)
        self.fondo_tk = ImageTk.PhotoImage(fondo)
        self.fondo_label = tk.Label(self.raiz, image=self.fondo_tk, bd=0)
        self.fondo_label.place(x=0, y=0, relwidth=1, relheight=1)

    def _construir_paneles_imagen(self) -> None:
        EtiquetaVerticalImagen(self.raiz, "IMAGEN ORIGINAL", ancho=109, alto=301).place(x=31, y=26, width=109, height=301)
        EtiquetaVerticalImagen(self.raiz, "IMAGEN FILTRO", ancho=109, alto=300).place(x=31, y=337, width=109, height=300)

        self.panel_entrada = PanelImagenAjustable(self.raiz, ancho=584, alto=301, radio=12)
        self.panel_entrada.place(x=165, y=26, width=584, height=301)

        self.panel_salida = PanelImagenAjustable(self.raiz, ancho=584, alto=300, radio=12)
        self.panel_salida.place(x=165, y=337, width=584, height=300)

    def _construir_panel_control(self) -> None:
        PanelDerechoFigma(self.raiz, ancho=378, alto=611).place(x=777, y=26, width=378, height=611)

        tk.Label(
            self.raiz,
            text="Procesador de\nImágenes Digitales",
            bg=TEMA.fondo_panel,
            fg=TEMA.texto,
            font=("Segoe UI Semibold", 19),
            justify="center",
        ).place(x=824, y=65, width=285, height=64)

        self.selector_filtros = SelectorFiltroDesplegable(
            self.raiz,
            opciones=self.nombres_filtros,
            al_cambiar=self._al_cambiar_filtro,
            valor_inicial=self.filtro_actual,
            ancho=289,
            alto=36,
        )
        self.selector_filtros.place(x=821, y=191, width=289, height=36)

        self._construir_botones()

    def _construir_botones(self) -> None:
        x = 821
        ancho = 289
        alto = 47

        BotonFigma(self.raiz, "CARGAR IMAGEN", self.cargar_imagen, "principal", ancho=ancho, alto=alto).place(x=x, y=276)
        BotonFigma(self.raiz, "APLICAR FILTRO", self.aplicar_filtro_seleccionado, "principal", ancho=ancho, alto=alto).place(x=x, y=337)
        BotonFigma(self.raiz, "BORRAR FILTRO", self.borrar_filtro, "secundario_cian", ancho=ancho, alto=45).place(x=x, y=386)
        BotonFigma(self.raiz, "GUARDAR IMAGEN CON FILTRO", self.guardar_resultado, "principal", ancho=ancho, alto=47).place(x=x, y=440)
        BotonFigma(self.raiz, "ABRIR CÁMARA", self.iniciar_camara, "secundario_azul", ancho=141, alto=43).place(x=x, y=494)
        BotonFigma(self.raiz, "CERRAR CÁMARA", self.detener_camara, "secundario_cian", ancho=141, alto=43).place(x=970, y=494)
        BotonFigma(self.raiz, "SALIR", self.cerrar, "peligro", ancho=ancho, alto=47).place(x=x, y=548)

    def _conectar_atajos(self) -> None:
        self.raiz.bind("<Control-o>", lambda _evento: self.cargar_imagen())
        self.raiz.bind("<Control-s>", lambda _evento: self.guardar_resultado())
        self.raiz.bind("<Escape>", lambda _evento: self.cerrar())

    def _al_cambiar_filtro(self, nombre_filtro: str) -> None:
        self.filtro_actual = nombre_filtro

    def cargar_imagen(self) -> None:
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if not ruta:
            return

        try:
            self.detener_camara(mostrar_mensaje=False, limpiar_paneles=False)
            self.imagen_original = leer_imagen_rgb(ruta)
            self.imagen_procesada = None
            self.ruta_actual = ruta
            self.panel_entrada.mostrar_imagen(self.imagen_original, modo="contener")
            self.panel_salida.limpiar()
            self._actualizar_estado("Imagen cargada correctamente")
            print("Imagen cargada correctamente")
        except Exception as error:
            messagebox.showerror("Error al cargar", str(error))
            self._actualizar_estado("No se pudo cargar la imagen.")

    def aplicar_filtro_seleccionado(self) -> None:
        if self.imagen_original is None:
            messagebox.showwarning("Imagen requerida", "Primero carga una imagen o inicia la cámara.")
            return

        try:
            resultado = self._procesar(self.imagen_original)
            self.imagen_procesada = resultado.imagen
            self.panel_salida.mostrar_imagen(self.imagen_procesada, modo="contener")
            self._actualizar_estado(resultado.mensaje)
            print("Filtro aplicado")
        except Exception as error:
            messagebox.showerror("Error al procesar", str(error))
            self._actualizar_estado("No se pudo aplicar el filtro.")

    def _procesar(self, imagen) -> ResultadoFiltro:
        nombre_filtro = self.selector_filtros.obtener()
        return ProcesadorFiltrosImagen.aplicar(nombre_filtro, imagen)

    def borrar_filtro(self) -> None:
        self.imagen_procesada = None
        self.panel_salida.limpiar()
        self.selector_filtros.seleccionar(ProcesadorFiltrosImagen.FILTRO_PREDETERMINADO, notificar=False)
        self.filtro_actual = ProcesadorFiltrosImagen.FILTRO_PREDETERMINADO
        self._actualizar_estado("Filtro borrado. La imagen original se mantiene.")

    def guardar_resultado(self) -> None:
        if self.imagen_procesada is None:
            messagebox.showwarning("Resultado requerido", "No hay una imagen procesada para guardar.")
            return

        ruta = filedialog.asksaveasfilename(
            title="Guardar resultado",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg *.jpeg")],
        )
        if not ruta:
            return

        try:
            guardar_imagen_rgb(ruta, self.imagen_procesada)
            self._actualizar_estado("Imagen con filtro guardada correctamente")
            print("Imagen con filtro guardada correctamente")
        except Exception as error:
            messagebox.showerror("Error al guardar", str(error))
            self._actualizar_estado("No se pudo guardar el resultado.")

    def iniciar_camara(self) -> None:
        self.detener_camara(mostrar_mensaje=False, limpiar_paneles=False)
        if not self.controlador_camara.iniciar():
            messagebox.showerror("Cámara no disponible", "No se pudo acceder a la cámara.")
            self._actualizar_estado("No se pudo iniciar la cámara.")
            return

        self.panel_entrada.limpiar()
        self.panel_salida.limpiar()
        self._actualizar_estado("Cámara iniciada. El filtro se aplica en tiempo real.")
        print("camara activada")
        self._actualizar_loop_camara()

    def _actualizar_loop_camara(self) -> None:
        frame = self.controlador_camara.leer_frame_rgb()
        if frame is None:
            self.detener_camara(mostrar_mensaje=False, limpiar_paneles=True)
            messagebox.showerror("Error de cámara", "No se pudo capturar video.")
            self._actualizar_estado("La cámara dejó de enviar video.")
            return

        self.imagen_original = frame
        self.panel_entrada.mostrar_imagen(frame, modo="cubrir")

        try:
            resultado = self._procesar(frame)
            self.imagen_procesada = resultado.imagen
            self.panel_salida.mostrar_imagen(self.imagen_procesada, modo="cubrir")
        except Exception:
            self.imagen_procesada = frame
            self.panel_salida.mostrar_imagen(frame, modo="cubrir")

        self.tarea_camara = self.raiz.after(self.RETARDO_CAMARA_MS, self._actualizar_loop_camara)

    def detener_camara(self, mostrar_mensaje: bool = True, limpiar_paneles: bool = True) -> None:
        if self.tarea_camara is not None:
            self.raiz.after_cancel(self.tarea_camara)
            self.tarea_camara = None

        estaba_activa = self.controlador_camara.esta_activa
        self.controlador_camara.detener()

        if estaba_activa and limpiar_paneles:
            self._limpiar_paneles_imagen()

        if mostrar_mensaje and estaba_activa:
            self._actualizar_estado("Cámara detenida. Las dos vistas quedaron en negro.")

    def _limpiar_paneles_imagen(self) -> None:
        self.imagen_original = None
        self.imagen_procesada = None
        self.panel_entrada.limpiar()
        self.panel_salida.limpiar()

    def _actualizar_estado(self, mensaje: str) -> None:
        self.mensaje_estado = mensaje

    def cerrar(self) -> None:
        self.detener_camara(mostrar_mensaje=False, limpiar_paneles=False)
        self.raiz.destroy()
