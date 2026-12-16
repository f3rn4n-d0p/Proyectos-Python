# Clima por correo

Consulta el clima de una ciudad en la API de OpenWeatherMap y lo manda por correo con el servidor SMTP de Gmail.

## Cómo usarlo

1. Saca una clave gratis en openweathermap.org.
2. En Gmail crea una contraseña de aplicación (no uses tu contraseña normal).
3. Copia `.env.example` a `.env` y completa tus datos. El `.env` no se sube a GitHub.
4. Corre:

```
pip install -r requirements.txt
python clima_por_correo.py
```
