#!/usr/bin/env python3
"""Preparar Cardenal: convierte el codigo de SpamBlocker (aj3423/SpamBlocker) en Cardenal.

Uso: python3 preparar.py <carpeta del codigo>
Si el codigo original cambio y algo no se encuentra, falla diciendo que.
Solo cambia ID, nombre, firma, icono y colores; las funciones quedan iguales.
"""
import pathlib
import re
import sys

APP_ID = "gonzalo.cardenal"
NOMBRE = "Cardenal"

# Colores del tema Cardenal (oscuro carbon, rojo cardenal, pico naranja)
FONDO_APP = "0xFF141215"   # fondo de la app (antes gris 1E1E1E)
ROJO = "0xFFE0444B"        # botones, casillas y lo activado (antes verde azulado)
GRIS_BLOQUEO = "0xFFC2B8BA"  # bloqueado/errores en gris, para no confundir con el rojo de la app
VERDE = "0xFF3FAE77"       # permitido
FONDO_ICONO = "#F6E1DA"    # rosado claro detras del cardenal

raiz = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
res = raiz / "app/src/main/res"


def falla(msg):
    print(f"::error::preparar.py (Cardenal): {msg}")
    sys.exit(1)


def leer(rel):
    ruta = raiz / rel
    if not ruta.exists():
        falla(f"no existe {rel}")
    return ruta, ruta.read_text(encoding="utf-8")


def cambiar(rel, viejo_regex, nuevo, minimo=1, desc=""):
    ruta, t = leer(rel)
    t2, n = re.subn(viejo_regex, nuevo, t)
    if n < minimo:
        falla(f"no encontre {desc or viejo_regex} en {rel} ({n} de {minimo})")
    ruta.write_text(t2, encoding="utf-8")
    return n


def escribir(rel, texto):
    ruta = raiz / rel
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


# 0. settings.gradle.kts: quitar el complemento foojay (solo descarga JDKs; el proyecto
#    no lo usa y su version 1.0.0 no se encontro en Actions: primera compilacion 2026-12-16)
cambiar("settings.gradle.kts",
        r'plugins \{\s*id\("org\.gradle\.toolchains\.foojay-resolver-convention"\)[^\n]*\n\}\n?',
        "", desc="complemento foojay")
print("[0] complemento foojay quitado")

# 1. ID de la app (variante F-Droid; el namespace se queda en spam.blocker)
GRADLE = "app/build.gradle.kts"
cambiar(GRADLE, r'(create\("fdroid"\)\s*\{[^}]*?applicationId = )"spam\.blocker"',
        lambda m: m.group(1) + f'"{APP_ID}"', desc="applicationId de la variante fdroid")
print(f"[1] ID = {APP_ID}")

# 2. Firma: la clave colibri llega por la variable CARDENAL_KEYSTORE (PKCS12)
cambiar(GRADLE, r'storeFile = file\("\.\./\.\./keystore\.jks"\)',
        'storeFile = file(System.getenv("CARDENAL_KEYSTORE") ?: "../../keystore.jks")\n'
        '            storeType = "pkcs12"', desc="storeFile de la firma")
print("[2] firma con la clave del workflow")

# 3. Nombre: app_name -> Cardenal en todos los idiomas
total = 0
for f in sorted(res.glob("values*/strings_*.xml")):
    t = f.read_text(encoding="utf-8")
    t2, n = re.subn(r'(<string name="app_name"[^>]*>)[^<]*(</string>)',
                    lambda m: m.group(1) + NOMBRE + m.group(2), t)
    if n:
        total += n
        f.write_text(t2, encoding="utf-8")
_, base = leer("app/src/main/res/values/strings_1.xml")
if f'<string name="app_name">{NOMBRE}</string>' not in base:
    falla("no pude cambiar app_name en values/strings_1.xml")
print(f"[3] nombre {NOMBRE} en {total} idiomas")

# 4. Icono: cardenal rojo con copete, antifaz negro y pico naranja, en una rama
CUERPO = """        <path android:fillColor="#6B4A2E" android:pathData="M34 81h56v4h-56z"/>
        <path android:fillColor="#3A2A22" android:pathData="M55 71L57 71L55 82L53 82Z"/>
        <path android:fillColor="#3A2A22" android:pathData="M63 71h2v11h-2z"/>
        <path android:fillColor="#9E1B22" android:pathData="M78 56L96 64L94 72L78 62Z"/>
        <path android:fillColor="#C8232C" android:pathData="M39 58a21 15 0 1 0 42 0a21 15 0 1 0 -42 0Z"/>
        <path android:fillColor="#9E1B22" android:pathData="M44 48Q62 42 80 54Q68 64 50 60Z"/>
        <path android:fillColor="#C8232C" android:pathData="M40 30L50 10L56 32Z"/>
        <path android:fillColor="#C8232C" android:pathData="M31 40a13 13 0 1 0 26 0a13 13 0 1 0 -26 0Z"/>
        <path android:fillColor="#1A1A1A" android:pathData="M30 35L47 33L45 49L32 47Z"/>
        <path android:fillColor="#F0A63A" android:pathData="M34 37L21 41L34 46Z"/>
        <path android:fillColor="#F6E1DA" android:pathData="M40.1 38a1.9 1.9 0 1 0 3.8 0a1.9 1.9 0 1 0 -3.8 0Z"/>
"""
CUERPO_MONO = """        <path android:fillColor="#FFFFFF" android:pathData="M34 81h56v4h-56z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M55 71L57 71L55 82L53 82Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M63 71h2v11h-2z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M78 56L96 64L94 72L78 62Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M39 58a21 15 0 1 0 42 0a21 15 0 1 0 -42 0Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M40 30L50 10L56 32Z"/>
        <path android:fillColor="#FFFFFF" android:fillType="evenOdd" android:pathData="M31 40a13 13 0 1 0 26 0a13 13 0 1 0 -26 0ZM39.6 38a2.4 2.4 0 1 0 4.8 0a2.4 2.4 0 1 0 -4.8 0Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M34 37L21 41L34 46Z"/>
"""


def vector(cuerpo, ancho="108dp", escala="0.62"):
    # El dibujo mide 100x100; se centra (el ave ocupa x 21-96, y 10-85) y se achica
    # para quedar dentro de la zona segura del icono adaptativo.
    return f"""<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="{ancho}" android:height="{ancho}" android:viewportWidth="100" android:viewportHeight="100">
    <group android:pivotX="50" android:pivotY="50" android:scaleX="{escala}" android:scaleY="{escala}">
    <group android:translateX="-8" android:translateY="3">
{cuerpo}    </group>
    </group>
</vector>
"""


FONDO = f"""<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="100" android:viewportHeight="100">
    <path android:fillColor="{FONDO_ICONO}" android:pathData="M0 0h100v100H0z"/>
</vector>
"""
ICONO = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/cardenal_fondo" />
    <foreground android:drawable="@drawable/cardenal_frente" />
    <monochrome android:drawable="@drawable/cardenal_mono" />
</adaptive-icon>
"""
for nombre in ("ic_launcher.xml", "ic_launcher_round.xml"):
    leer(f"app/src/main/res/mipmap-anydpi-v26/{nombre}")
    escribir(f"app/src/main/res/mipmap-anydpi-v26/{nombre}", ICONO)
escribir("app/src/main/res/drawable/cardenal_frente.xml", vector(CUERPO))
escribir("app/src/main/res/drawable/cardenal_mono.xml", vector(CUERPO_MONO))
escribir("app/src/main/res/drawable/cardenal_fondo.xml", FONDO)
print("[4] icono de cardenal listo")

# 5. Tema Cardenal (solo colores). Son los colores de fabrica; se pueden cambiar
#    en la app (Ajustes -> colores) como en SpamBlocker.
COLORES = "app/src/main/java/spam/blocker/ui/theme/Color.kt"
for nombre_color, valor in (("Black1E1E1E", FONDO_APP), ("Teal200", ROJO),
                            ("Salmon", GRIS_BLOQUEO), ("Emerald", VERDE)):
    cambiar(COLORES, rf"(val {nombre_color}\s*=\s*Color\()0x[0-9A-Fa-f]{{8}}(\))",
            lambda m, v=valor: m.group(1) + v + m.group(2), desc=f"color {nombre_color}")
# Color principal de Material (cursores, selecciones) en rojo cardenal
cambiar("app/src/main/java/spam/blocker/ui/theme/Theme.kt", r"colorScheme = darkColorScheme\(",
        f"colorScheme = darkColorScheme(\n            primary = androidx.compose.ui.graphics.Color({ROJO}),",
        desc="darkColorScheme")
print("[5] tema Cardenal (carbon, rojo cardenal; bloqueado en gris)")

print("Listo: codigo preparado para Cardenal")
