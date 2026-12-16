# Alerta de precio de BTC por Telegram

Bot en Python que cada 5 minutos manda por Telegram el precio de Bitcoin en dólares y en soles. También avisa una sola vez cuando el precio sube o baja de los umbrales que definas.

Usa la API de CoinGecko para el precio y exchangerate-api (con Frankfurter de respaldo) para el tipo de cambio.

## Cómo usarlo

1. Crea un bot con @BotFather en Telegram y copia el token.
2. Copia `.env.example` a `.env` y pon tu token y tu chat ID. El `.env` no se sube a GitHub.
3. Cambia los umbrales y el intervalo en la parte de configuración del script.
4. Corre:

```
pip install -r requirements.txt
python alerta_btc.py
```
