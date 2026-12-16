# Librerías y APIs
import os
import re
import threading
import requests
import yt_dlp
import pygame
import tkinter as tk
from tkinter import ttk, messagebox

# Variables
HEADERS = {"User-Agent": "lyrics-terminal-sync/1.0"}
BASE_URL = "https://lrclib.net/api"
CARPETA = "musica_descargada"
COLORES = ["#00bcd4", "#e040fb", "#fbc02d", "#4caf50"]


# ---------- Funciones (las mismas de tu código) ----------
def buscar_musica(query):
    resp = requests.get(f"{BASE_URL}/search", params={"q": query}, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.json()


def obtener_letra(cancion):
    resp = requests.get(f"{BASE_URL}/get/{cancion['id']}", headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.json().get("syncedLyrics")


def parsear_lrc(lrc_texto):
    if not lrc_texto:
        return []
    patron = re.compile(r"\[(\d+):(\d+(?:\.\d+)?)\](.*)")
    lineas = []
    for linea in lrc_texto.split("\n"):
        match = patron.match(linea)
        if match:
            minutos, segundos, letra = match.groups()
            tiempo = int(minutos) * 60 + float(segundos)
            lineas.append((tiempo, letra.strip()))
    return lineas


class ReproductorAudio:
    def __init__(self, carpeta=CARPETA):
        self.carpeta = carpeta
        os.makedirs(self.carpeta, exist_ok=True)
        pygame.mixer.init()

    def descargar_audio(self, artista, titulo):
        query = f"{artista} {titulo} audio"
        ruta_salida = os.path.join(self.carpeta, "cancion_actual")
        opciones = {
            "format": "bestaudio/best",
            "outtmpl": ruta_salida + ".%(ext)s",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
            "quiet": True,
            "default_search": "ytsearch1",
            "noplaylist": True,
        }
        with yt_dlp.YoutubeDL(opciones) as ydl:
            ydl.download([query])
        return ruta_salida + ".mp3"

    def reproducir(self, ruta_mp3):
        pygame.mixer.music.load(ruta_mp3)
        pygame.mixer.music.play()

    def pausar(self):
        pygame.mixer.music.pause()

    def continuar(self):
        pygame.mixer.music.unpause()

    def detener(self):
        pygame.mixer.music.stop()
        try:
            pygame.mixer.music.unload()  # libera el archivo para poder sobrescribirlo
        except AttributeError:
            pass


# ---------- Ventana ----------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Karaoke Sync")
        self.geometry("620x620")

        self.reproductor = ReproductorAudio()
        self.resultados = []
        self.lineas = []
        self.indice = 0
        self.activo = False
        self.pausado = False

        self._crear_widgets()
        self.protocol("WM_DELETE_WINDOW", self._cerrar)

    def _crear_widgets(self):
        # Búsqueda
        frame_busqueda = ttk.Frame(self, padding=10)
        frame_busqueda.pack(fill="x")
        ttk.Label(frame_busqueda, text="¿Qué música desea escuchar?").pack(anchor="w")
        self.entrada = ttk.Entry(frame_busqueda)
        self.entrada.pack(side="left", fill="x", expand=True, pady=5)
        self.entrada.bind("<Return>", lambda e: self.buscar())
        self.btn_buscar = ttk.Button(frame_busqueda, text="Buscar", command=self.buscar)
        self.btn_buscar.pack(side="left", padx=(8, 0))

        # Resultados
        frame_lista = ttk.Frame(self, padding=(10, 0))
        frame_lista.pack(fill="x")
        self.lista = tk.Listbox(frame_lista, height=8, exportselection=False)
        self.lista.pack(side="left", fill="x", expand=True)
        scroll = ttk.Scrollbar(frame_lista, command=self.lista.yview)
        scroll.pack(side="right", fill="y")
        self.lista.config(yscrollcommand=scroll.set)
        self.lista.bind("<Double-Button-1>", lambda e: self.reproducir())

        # Botones de control
        frame_btn = ttk.Frame(self, padding=10)
        frame_btn.pack(fill="x")
        self.btn_play = ttk.Button(frame_btn, text="▶ Reproducir", command=self.reproducir)
        self.btn_play.pack(side="left")
        self.btn_pausa = ttk.Button(frame_btn, text="⏸ Pausar", command=self.pausar, state="disabled")
        self.btn_pausa.pack(side="left", padx=8)
        self.btn_stop = ttk.Button(frame_btn, text="⏹ Detener", command=self.detener, state="disabled")
        self.btn_stop.pack(side="left")

        # Estado
        self.estado = tk.StringVar(value="Escribe una canción y presiona Buscar.")
        ttk.Label(self, textvariable=self.estado, padding=(10, 0)).pack(anchor="w")

        # Letra (karaoke)
        self.texto = tk.Text(self, bg="#111", fg="white", font=("Segoe UI", 14),
                             state="disabled", wrap="word", padx=10, pady=10)
        self.texto.pack(fill="both", expand=True, padx=10, pady=10)
        for i, color in enumerate(COLORES):
            self.texto.tag_config(f"c{i}", foreground=color)

    # ----- Búsqueda -----
    def buscar(self):
        query = self.entrada.get().strip()
        if not query:
            return
        self.btn_buscar.config(state="disabled")
        self.estado.set("Buscando...")
        threading.Thread(target=self._hilo_buscar, args=(query,), daemon=True).start()

    def _hilo_buscar(self, query):
        try:
            res = buscar_musica(query)
            self.after(0, self._mostrar_resultados, res)
        except Exception as e:
            self.after(0, self._error, f"Error al buscar: {e}")

    def _mostrar_resultados(self, res):
        self.btn_buscar.config(state="normal")
        self.resultados = res[:15]
        self.lista.delete(0, "end")
        if not self.resultados:
            self.estado.set("No se encontraron resultados.")
            return
        for item in self.resultados:
            self.lista.insert("end", f"{item.get('trackName')} - {item.get('artistName')}")
        self.estado.set("Selecciona una canción y presiona Reproducir.")

    # ----- Reproducir -----
    def reproducir(self):
        sel = self.lista.curselection()
        if not sel:
            messagebox.showinfo("Aviso", "Selecciona una canción de la lista.")
            return
        cancion = self.resultados[sel[0]]
        self.detener()
        self.btn_play.config(state="disabled")
        self.estado.set("Obteniendo letra y descargando audio...")
        threading.Thread(target=self._hilo_preparar, args=(cancion,), daemon=True).start()

    def _hilo_preparar(self, cancion):
        try:
            lrc = obtener_letra(cancion)
            if not lrc:
                self.after(0, self._error, "No hay letra sincronizada para esta canción.")
                return
            lineas = parsear_lrc(lrc)
            ruta = self.reproductor.descargar_audio(
                cancion.get("artistName", ""), cancion.get("trackName", ""))
            self.after(0, self._iniciar_karaoke, lineas, ruta, cancion)
        except Exception as e:
            self.after(0, self._error, f"Error: {e}")

    def _iniciar_karaoke(self, lineas, ruta, cancion):
        self.lineas = lineas
        self.indice = 0
        self.activo = True
        self.pausado = False
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.config(state="disabled")

        self.reproductor.reproducir(ruta)
        self.estado.set(f"Reproduciendo: {cancion.get('trackName')} - {cancion.get('artistName')}")
        self.btn_pausa.config(state="normal", text="⏸ Pausar")
        self.btn_stop.config(state="normal")
        self._tick()

    def _tick(self):
        """Reemplaza el time.sleep() del karaoke: revisa cada 100 ms qué línea toca."""
        if not self.activo:
            return
        pos = pygame.mixer.music.get_pos() / 1000  # segundos reales de audio
        while self.indice < len(self.lineas) and self.lineas[self.indice][0] <= pos:
            texto = self.lineas[self.indice][1]
            self.texto.config(state="normal")
            self.texto.insert("end", texto + "\n", f"c{self.indice % len(COLORES)}")
            self.texto.see("end")
            self.texto.config(state="disabled")
            self.indice += 1

        if not pygame.mixer.music.get_busy() and not self.pausado:
            self.detener()
            self.estado.set("Canción terminada.")
            return
        self.after(100, self._tick)

    # ----- Controles -----
    def pausar(self):
        if not self.activo:
            return
        if self.pausado:
            self.reproductor.continuar()
            self.pausado = False
            self.btn_pausa.config(text="⏸ Pausar")
        else:
            self.reproductor.pausar()
            self.pausado = True
            self.btn_pausa.config(text="▶ Continuar")

    def detener(self):
        self.activo = False
        self.pausado = False
        self.reproductor.detener()
        self.btn_play.config(state="normal")
        self.btn_pausa.config(state="disabled", text="⏸ Pausar")
        self.btn_stop.config(state="disabled")

    def _error(self, mensaje):
        self.btn_buscar.config(state="normal")
        self.btn_play.config(state="normal")
        self.estado.set(mensaje)
        messagebox.showerror("Error", mensaje)

    def _cerrar(self):
        self.detener()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()