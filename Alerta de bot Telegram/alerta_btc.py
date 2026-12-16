"""
Alerta de precio de BTC via Telegram
------------------------------------
- Manda el precio de BTC (USD y soles) cada INTERVALO_SEGUNDOS.
- Manda una alerta aparte si BTC sube o baja de los umbrales que definas.
"""
import os
import requests
import time
import traceback
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# ============ CONFIGURACION - EDITA ESTO ============

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")  # se lee del archivo .env
CHAT_ID = os.getenv("CHAT_ID")  # se lee del archivo .env

# Umbrales en USD. Pon None si no quieres usar alguno.
PRECIO_ALERTA_SUBIDA = 85000   # Avisa si BTC sube de este precio
PRECIO_ALERTA_CAIDA = 60000    # Avisa si BTC baja de este precio

# Cada cuantos segundos manda el precio (300 = 5 minutos)
INTERVALO_SEGUNDOS = 300

# =====================================================


def obtener_tipo_cambio_usd_pen():
    """Tipo de cambio USD -> PEN, con API de respaldo."""
    try:
        r = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=10)
        r.raise_for_status()
        return r.json()["rates"]["PEN"]
    except Exception as e:
        print(f"[AVISO] Fallo API principal de tipo de cambio: {e}")

    r = requests.get(
        "https://api.frankfurter.app/latest",
        params={"from": "USD", "to": "PEN"},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["rates"]["PEN"]


def obtener_precio_btc():
    """Precio actual de BTC en USD y su equivalente en soles."""
    r = requests.get(
        "https://api.coingecko.com/api/v3/simple/price",
        params={"ids": "bitcoin", "vs_currencies": "usd"},
        timeout=10,
    )
    r.raise_for_status()
    precio_usd = r.json()["bitcoin"]["usd"]
    precio_pen = precio_usd * obtener_tipo_cambio_usd_pen()
    return precio_usd, precio_pen


def enviar_telegram(mensaje):
    """Envia un mensaje al chat configurado."""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN.strip()}/sendMessage"
    payload = {"chat_id": CHAT_ID.strip(), "text": mensaje}
    try:
        r = requests.post(url, data=payload, timeout=10)
        if r.status_code != 200:
            print(f"[ERROR] Telegram respondio {r.status_code}: {r.text}")
        else:
            print("[OK] Mensaje enviado a Telegram")
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] No se pudo conectar con Telegram: {e}")


def main():
    if not TELEGRAM_TOKEN or not CHAT_ID:
        print("Falta TELEGRAM_TOKEN o CHAT_ID. Revisa tu archivo .env")
        return

    print("Iniciando monitoreo de precio de BTC...")
    print(f"Alerta de subida: {PRECIO_ALERTA_SUBIDA} USD")
    print(f"Alerta de caida: {PRECIO_ALERTA_CAIDA} USD")
    print(f"Revisando cada {INTERVALO_SEGUNDOS} segundos.\n")

    enviar_telegram("✅ Bot de precio de BTC activado")

    ya_aviso_subida = False
    ya_aviso_caida = False

    while True:
        try:
            precio_usd, precio_pen = obtener_precio_btc()
            hora = datetime.now().strftime("%H:%M:%S")
            print(f"[{hora}] BTC: ${precio_usd:,.2f} USD | S/ {precio_pen:,.2f} PEN")

            # Mensaje periodico con el precio
            enviar_telegram(
                f"💰 Precio de BTC\n"
                f"\n${precio_usd:,.2f} USD\n"
                f"S/ {precio_pen:,.2f} PEN\n"
                f"₿ BTC a las {hora}\n"
            )

            # Alerta de subida
            if PRECIO_ALERTA_SUBIDA is not None:
                if precio_usd >= PRECIO_ALERTA_SUBIDA and not ya_aviso_subida:
                    enviar_telegram(
                        f"🚀 ALERTA: BTC supero ${PRECIO_ALERTA_SUBIDA:,.0f} USD\n"
                        f"Precio actual: ${precio_usd:,.2f} (S/ {precio_pen:,.2f})"
                    )
                    ya_aviso_subida = True
                elif precio_usd < PRECIO_ALERTA_SUBIDA:
                    ya_aviso_subida = False

            # Alerta de caida
            if PRECIO_ALERTA_CAIDA is not None:
                if precio_usd <= PRECIO_ALERTA_CAIDA and not ya_aviso_caida:
                    enviar_telegram(
                        f"📉 ALERTA: BTC bajo de ${PRECIO_ALERTA_CAIDA:,.0f} USD\n"
                        f"Precio actual: ${precio_usd:,.2f} (S/ {precio_pen:,.2f})"
                    )
                    ya_aviso_caida = True
                elif precio_usd > PRECIO_ALERTA_CAIDA:
                    ya_aviso_caida = False

        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Problema al consultar el precio: {e}")
        except Exception as e:
            print(f"[ERROR] Error inesperado: {e}")
            traceback.print_exc()

        time.sleep(INTERVALO_SEGUNDOS)


if __name__ == "__main__":
    main()