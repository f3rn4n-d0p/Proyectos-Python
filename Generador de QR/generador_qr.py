from pathlib import Path

import qrcode
from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageFont, ImageOps
from qrcode.constants import ERROR_CORRECT_H
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.colormasks import SolidFillColorMask
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer

CARPETA = Path(__file__).parent

# ---- Personaliza aquí ----
COLOR = "#000000"      # color del QR. Ej: "#000000" negro
FONDO = "#FFFFFF"      # color de fondo
TEXTO_PIE = ""    # texto debajo del QR ("" para quitarlo)
TAMANO = 30            # píxeles por cuadrito (más alto = más nítido)

# El logo sale con sus colores originales; al crear el QR te pregunta si quieres cambiarlo.
LOGO_UMBRAL = 128       # 0-255: para "bn" y "tinte" (más alto = más negro)
LOGO_TAMANO = 0.22      # fracción del QR que ocupa el logo (máx. ~0.25)
LOGO_ANILLO = False     # True = anillo de color alrededor del logo
LOGO_BORDE = 0.4        # grosor del borde de fondo (0 = sin borde, 1 = grueso)
# --------------------------


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def limpiar_ruta(texto):
    """Quita comillas que aparecen al arrastrar o copiar rutas."""
    return texto.strip().strip('"').strip("'")


COLORES = {  # nombres en español (además de cualquier color en inglés, hex o RGB)
    "rojo": "#D32F2F", "azul": "#1565C0", "verde": "#2E7D32", "negro": "#000000",
    "naranja": "#EF6C00", "morado": "#6A1B9A", "rosa": "#D81B60", "amarillo": "#F9A825",
    "celeste": "#4FC3F7", "turquesa": "#00ACC1", "violeta": "#8E24AA", "lila": "#B39DDB",
    "fucsia": "#E91E63", "marron": "#6D4C41", "marrón": "#6D4C41", "beige": "#D7CCC8",
    "gris": "#757575", "blanco": "#FFFFFF", "celeste claro": "#B3E5FC", "verde limon": "#C0CA33",
    "verde oscuro": "#1B5E20", "azul marino": "#0D1B4C", "azul oscuro": "#0D47A1",
    "vino": "#7B1E3A", "guinda": "#880E4F", "coral": "#FF7043", "plata": "#B0B0B0",
}


def parsear_color(texto):
    """Acepta nombre (español o inglés), #hex (3 o 6 dígitos) o R,G,B. Devuelve '#RRGGBB' o None."""
    t = texto.strip().lower()
    if t in COLORES:
        return COLORES[t]
    t = t.replace(" ", "") if t.replace(" ", "").replace(",", "").isdigit() else t
    try:
        r, g, b = ImageColor.getrgb(t if t.startswith(("#", "rgb")) or t.isalpha() else
                                    ("rgb(" + t + ")" if "," in t else "#" + t))[:3]
        return "#{:02X}{:02X}{:02X}".format(r, g, b)
    except (ValueError, TypeError):
        return None


def elegir_modo_logo(texto):
    """Convierte lo que escribe el usuario en (modo, color)."""
    t = texto.strip().lower()
    if t in ("", "o", "original"):
        return "original", None
    if t in ("g", "gris"):
        return "gris", None
    if t in ("d", "dorado", "oro"):
        return "dorado", None
    if t in ("n", "bn", "blanco y negro"):
        return "bn", None
    c = parsear_color(t)
    if c:
        return "tinte", c
    return None, None


def procesar_logo(foto, modo="original", color="#000000"):
    """Aplica el modo de color elegido conservando la transparencia."""
    alfa = foto.split()[3]
    # fondo transparente -> blanco, para que no cuente como negro
    base = Image.new("RGBA", foto.size, (255, 255, 255, 255))
    base.alpha_composite(foto)
    gris = ImageOps.grayscale(base.convert("RGB"))

    if modo == "gris":
        res = gris.convert("RGB")
    elif modo == "dorado":
        # degradado metálico: sombras oscuras, tono oro y brillos claros
        res = ImageOps.colorize(ImageOps.autocontrast(gris),
                                black="#6B4E0A", mid="#D4AF37", white="#FFF4B8")
    elif modo == "bn":
        res = gris.point(lambda p: 255 if p > LOGO_UMBRAL else 0).convert("RGB")
    elif modo == "tinte":
        bn = gris.point(lambda p: 255 if p > LOGO_UMBRAL else 0)
        res = ImageOps.colorize(bn, black=color, white=FONDO)
    else:
        res = foto.convert("RGB")

    res = res.convert("RGBA")
    res.putalpha(alfa)
    return res


def pegar_logo(img, ruta_logo, modo="original", color="#000000"):
    W = img.size[0]
    foto = procesar_logo(Image.open(ruta_logo).convert("RGBA"), modo, color)
    lado = int(W * LOGO_TAMANO)
    foto = ImageOps.fit(foto, (lado, lado), Image.LANCZOS)

    # máscara circular suavizada (se dibuja grande y se reduce)
    k = 4
    mascara = Image.new("L", (lado * k, lado * k), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, lado * k - 1, lado * k - 1), fill=255)
    mascara = mascara.resize((lado, lado), Image.LANCZOS)
    foto.putalpha(ImageChops.multiply(foto.split()[3], mascara))

    # disco de fondo con borde fino del color del QR
    borde = int(TAMANO * LOGO_BORDE)
    d = lado + borde * 2
    disco = Image.new("RGBA", (d * k, d * k), (0, 0, 0, 0))
    ImageDraw.Draw(disco).ellipse(
        (0, 0, d * k - 1, d * k - 1),
        fill=hex_rgb(FONDO) + (255,),
        outline=(hex_rgb(COLOR) + (255,)) if LOGO_ANILLO else None,
        width=k * 3,
    )
    disco = disco.resize((d, d), Image.LANCZOS)
    disco.alpha_composite(foto, (borde, borde))

    img.alpha_composite(disco, ((W - d) // 2, (W - d) // 2))


def crear_qr(contenido, ruta, logo=None, modo="original", color_logo="#000000"):
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, box_size=TAMANO, border=2)
    qr.add_data(contenido)
    qr.make(fit=True)
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        color_mask=SolidFillColorMask(back_color=hex_rgb(FONDO), front_color=hex_rgb(COLOR)),
    ).convert("RGBA")
    W = img.size[0]

    if logo:
        pegar_logo(img, logo, modo, color_logo)

    # Tarjeta con bordes redondeados y texto debajo
    pad = TAMANO * 2
    pie = TAMANO * 4 if TEXTO_PIE else 0
    tarjeta = Image.new("RGBA", (W + pad * 2, W + pad * 2 + pie), (0, 0, 0, 0))
    dib = ImageDraw.Draw(tarjeta)
    dib.rounded_rectangle(
        (0, 0, tarjeta.size[0] - 1, tarjeta.size[1] - 1),
        radius=TAMANO * 2, fill=hex_rgb(FONDO) + (255,), outline=hex_rgb(COLOR) + (255,), width=4,
    )
    tarjeta.alpha_composite(img, (pad, pad))

    if TEXTO_PIE:
        try:
            fuente = ImageFont.truetype("arialbd.ttf", TAMANO * 2)  # Windows
        except OSError:
            try:
                fuente = ImageFont.truetype("DejaVuSans-Bold.ttf", TAMANO * 2)
            except OSError:
                fuente = ImageFont.load_default()
        ancho = dib.textlength(TEXTO_PIE, font=fuente)
        dib.text(((tarjeta.size[0] - ancho) / 2, W + pad * 2 - TAMANO // 2),
                 TEXTO_PIE, font=fuente, fill=hex_rgb(COLOR))

    salida = Image.new("RGB", tarjeta.size, (255, 255, 255))
    salida.paste(tarjeta, mask=tarjeta.split()[3])
    salida.save(ruta)


def main():
    print("=== Generador de QR ===\n")
    while True:
        contenido = input("Pega la URL o el texto (vacío = salir): ").strip()
        if not contenido:
            print("Hasta luego.")
            break

        if Path(limpiar_ruta(contenido)).exists():
            print("\n⚠ Eso es un archivo de tu computadora. Un QR NO puede contener")
            print("  una foto o video: solo guarda texto o un enlace.")
            print("  Sube el archivo a Google Drive, YouTube, Dropbox, etc.,")
            print("  copia el enlace público y pega ESE enlace aquí.\n")
            continue

        if contenido.lower().startswith("www."):
            contenido = "https://" + contenido

        nombre = input("Nombre del archivo (Enter = 'qr'): ").strip() or "qr"
        logo = limpiar_ruta(input("Logo para el centro (Enter = ninguno): "))
        if logo:
            if not Path(logo).is_file() and (CARPETA / logo).is_file():
                logo = str(CARPETA / logo)
            if not Path(logo).is_file():
                print("  No encontré esa imagen, lo hago sin logo.")
                logo = None

        modo, color_logo = "original", None
        if logo:
            while True:
                resp = input("Color del logo (Enter = original, g = gris, n = blanco y negro, d = dorado,\n"
                             "  o cualquier color: nombre, #hex o R,G,B): ")
                modo, color_logo = elegir_modo_logo(resp)
                if modo:
                    break
                print("  No entendí ese color, intenta de nuevo.")

        ruta = CARPETA / f"{nombre}.png"
        crear_qr(contenido, ruta, logo or None, modo, color_logo)
        print(f"\n✔ Guardado en: {ruta}\n")

        if input("¿Hacer otro QR? (s/N): ").strip().lower() != "s":
            print("Listo.")
            break


if __name__ == "__main__":
    main()