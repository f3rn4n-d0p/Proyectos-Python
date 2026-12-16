import csv
import sys
from collections import defaultdict

archivo = sys.argv[1] if len(sys.argv) > 1 else "eventos_login_ejemplo.csv"

with open(archivo, encoding="utf-8") as f:
    lector = csv.DictReader(f)
    filas = list(lector)

print("Total de eventos leidos:", len(filas))


def extraer_campo(texto, nombre_campo):
    for linea in texto.split("\n"):
        linea = linea.strip()
        if linea.startswith(nombre_campo):
            partes = linea.split(":", 1)
            if len(partes) == 2:
                return partes[1].strip()
    return None


conteo_por_ip = defaultdict(int)
detalle_por_ip = defaultdict(list)

for fila in filas:
    mensaje = fila["Message"]
    ip = extraer_campo(mensaje, "Source Network Address") or extraer_campo(mensaje, "IpAddress")
    usuario = extraer_campo(mensaje, "Account Name")
    hora = fila["TimeCreated"]

    if ip:
        conteo_por_ip[ip] += 1
        detalle_por_ip[ip].append((usuario, hora))

UMBRAL_SOSPECHOSO = 3

print("")
print("--- REPORTE DE INTENTOS FALLIDOS ---")
print("")

resultados = []

for ip, cantidad in conteo_por_ip.items():
    if cantidad >= UMBRAL_SOSPECHOSO:
        nivel = "ALERTA - POSIBLE FUERZA BRUTA"
    else:
        nivel = "Normal"

    print("[" + nivel + "] IP:", ip, "| Intentos fallidos:", cantidad)

    for usuario, hora in detalle_por_ip[ip]:
        print("    -> Usuario intentado:", usuario, "| Hora:", hora)

    resultados.append({"ip": ip, "intentos": cantidad, "nivel": nivel})

with open("reporte_alertas.csv", "w", newline="", encoding="utf-8") as f:
    escritor = csv.DictWriter(f, fieldnames=["ip", "intentos", "nivel"])
    escritor.writeheader()
    escritor.writerows(resultados)

print("")
print("Reporte guardado en reporte_alertas.csv")