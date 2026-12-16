#Librerias y APIS

import requests #Solicitud De la Apis
import re   #Extraer la letra a tiemplo completo
import time #Poder determinar el tiempo
import os #Libreria capacitado paracomunicar con la PC
import yt_dlp   # Para descargar audio
import pygame   #Reproducir el audio 
from colorama import init, Fore, Style #Establecer colores en la interfaz lineal

init(autoreset=True) #activa colorama; sin esto, los colores no se ven bien en la consola de Windows


#variables  

Headers= {"User-Agent":"lyrics-terminal-sync/1.0"}
Base_url= "https://lrclib.net/api"
Carpeta= "musica_descargada"
Colores=[Fore.CYAN, Fore.MAGENTA, Fore.YELLOW, Fore.GREEN]

#Funciones (Buscar , elegir, obtener letra, parsear lrc, reproducir audio y karaoke)

def buscar_musica(query):
    resp = requests.get(f"{Base_url}/search", params={"q": query}, headers=Headers)
    resp.raise_for_status()
    return resp.json()


def elegir_musica(resultados):
    if not resultados:
        raise ValueError("No se encontraron resultados.")
    for i, item in enumerate(resultados[:15]):
        print(f"[{i + 1}] {item.get('trackName')} - {item.get('artistName')}")
    while True:
        try:
            idx= int(input("Seleccione una canción (1-15): ")) - 1
            if 0 <= idx < len(resultados[:15]):
                return resultados [idx]
            print("número invalido")
        except ValueError:
            print("Escribo un número valido")

def obtener_letra(canción):
    resp=requests.get(f"{Base_url}/get/{canción['id']}", headers=Headers)
    resp.raise_for_status()
    return resp.json() .get("syncedLyrics")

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

# Clase reproductor de audio (DIVIDE 2 cosas a la vez)
class reproductor_Audio:
    def __init__(self, carpeta=Carpeta):
        self.carpeta = carpeta
        os.makedirs (self.carpeta, exist_ok=True)
        pygame.mixer.init()

    def descargar_audio(self, artista,titulo):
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
    
    def reproducir_audio(self, ruta_mp3):
        pygame.mixer.music.load(ruta_mp3)
        pygame.mixer.music.play()

def Karaoke(lineas, reproductor, ruta_mp3):
    if not lineas:
        print("No hay letra sincronizada disponible.")
        return
    reproductor.reproducir_audio(ruta_mp3)
    inicio = time.time()

    for i, (tiempo,texto) in enumerate(lineas):
        transcurrido = time.time() - inicio
        espera = tiempo - transcurrido
        if espera > 0:
            time.sleep(espera)

        color = Colores[i % len(Colores)]
        print(f"{color}{texto}{Style.RESET_ALL}")
    while pygame.mixer.music.get_busy():
        time.sleep(0.5)

def main():
    query = input("Que musica desea escuchar: ")
    resultado = buscar_musica(query)
    if not resultado:
        print("No se encontraron resultados.")
        return

    cancion = elegir_musica(resultado)
    lrc = obtener_letra(cancion)
    if not lrc:
        print("No hay letra sincronizada para esta cancion.")
        return

    lineas = parsear_lrc(lrc)
    reproductor = reproductor_Audio()
    print("Descargando audio...")
    ruta_mp3 = reproductor.descargar_audio(cancion.get("artistName", ""), cancion.get("trackName", ""))

    Karaoke(lineas, reproductor, ruta_mp3)

if __name__ == "__main__":
    main()