import requests
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()


def obtener_clima(ciudad, api_key):
    """
    Obtiene el clima actual de una ciudad usando la API de OpenWeatherMap.

    :param ciudad: Nombre de la ciudad
    :param api_key: Tu clave de OpenWeatherMap
    :return: Tupla (temperatura, descripcion) o None si hay un error
    """
    url = f"http://api.openweathermap.org/data/2.5/weather?q={ciudad}&appid={api_key}&lang=es&units=metric"
    try:
        respuesta = requests.get(url)
        if respuesta.status_code == 200:
            datos = respuesta.json()
            temperatura = datos["main"]["temp"]
            descripcion = datos["weather"][0]["description"]
            return (temperatura, descripcion)
        else:
            print(f"Error al obtener el clima. Código de estado: {respuesta.status_code}")
            return None
    except Exception as e:
        print(f"Error al realizar la solicitud: {e}")
        return None


def enviar_email(remitente, password, destinatario, asunto, contenido):
    """
    Envía un correo electrónico usando el servidor SMTP de Gmail.

    :param remitente: Correo electrónico del remitente
    :param password: Contraseña (o contraseña de aplicación) del remitente
    :param destinatario: Correo electrónico del destinatario
    :param asunto: Asunto del correo electrónico
    :param contenido: Contenido del correo electrónico
    """
    # Creamos el mensaje de correo electrónico
    mensaje = MIMEMultipart()
    mensaje["From"] = remitente
    mensaje["To"] = destinatario
    mensaje["Subject"] = asunto

    # Agregamos el contenido (una sola vez)
    mensaje.attach(MIMEText(contenido, "plain"))

    try:
        # Conectamos con el servidor de Gmail en el puerto 587
        servidor = smtplib.SMTP("smtp.gmail.com", 587)
        servidor.starttls()
        servidor.login(remitente, password)
        servidor.sendmail(remitente, destinatario, mensaje.as_string())
        servidor.quit()
        print("Correo electrónico enviado correctamente.")
    except Exception as e:
        print(f"Error al enviar el correo electrónico: {e}")


if __name__ == "__main__":
    api_key = os.getenv("API_KEY")
    ciudad = os.getenv("CIUDAD")
    remitente = os.getenv("CORREO_REMITENTE")
    password = os.getenv("CONTRASENA")
    destinatario = os.getenv("CORREO_DESTINATARIO")

    # Obtenemos la información del clima
    resultado_clima = obtener_clima(ciudad, api_key)

    if resultado_clima:
        temperatura, descripcion = resultado_clima
        # Creamos el contenido del correo
        contenido = f"Hola, el clima en {ciudad} es de {temperatura}°C con {descripcion}."
        # Enviamos el correo
        enviar_email(remitente, password, destinatario, f"Clima en {ciudad}", contenido)
    else:
        print("No se pudo obtener la información del clima.")