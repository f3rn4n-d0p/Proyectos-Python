# Karaoke

Busca una canción, descarga el audio y muestra la letra sincronizada mientras suena. Tiene dos versiones:

- `karaoke_terminal.py`: la letra sale en colores en la terminal.
- `karaoke_ventana.py`: la misma idea con ventana (tkinter), lista de resultados y botones de reproducir, pausar y detener.

La letra viene de la API de lrclib.net. El audio se descarga con yt-dlp y se reproduce con pygame.

## Cómo usarlo

1. Instala FFmpeg en tu equipo.
2. `pip install -r requirements.txt`
3. Corre `python karaoke_terminal.py` o `python karaoke_ventana.py`.

Es un proyecto de práctica. yt-dlp descarga desde YouTube, así que revisa sus términos de uso antes de usarlo.
