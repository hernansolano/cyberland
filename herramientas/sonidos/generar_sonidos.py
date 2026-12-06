# genera los efectos de sonido del juego (acierto, error, recoger y comodín).
# son sonidos sintetizados por nosotros con ondas simples, así que no necesitan licencia.
# uso: py herramientas/sonidos/generar_sonidos.py  (los guarda en assets/sonidos)
import math
import os
import struct
import wave

FREQ = 44100
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SALIDA = os.path.join(RAIZ, "assets", "sonidos")


def nota(frecuencia, duracion, forma="triangulo", volumen=0.5, caida=6.0):
    """una nota con ataque corto y caída suave"""
    muestras = []
    n = int(FREQ * duracion)
    for i in range(n):
        t = i / FREQ
        fase = (frecuencia * t) % 1.0
        if forma == "cuadrada":
            onda = 1.0 if fase < 0.5 else -1.0
        elif forma == "seno":
            onda = math.sin(2 * math.pi * fase)
        else:  # triángulo, suena más suave que la cuadrada
            onda = 4 * abs(fase - 0.5) - 1
        ataque = min(1.0, t / 0.008)
        envolvente = ataque * math.exp(-caida * t)
        muestras.append(onda * envolvente * volumen)
    return muestras


def deslizar(f0, f1, duracion, forma="cuadrada", volumen=0.35):
    """un tono que cambia de frecuencia, para el error"""
    muestras = []
    n = int(FREQ * duracion)
    fase = 0.0
    for i in range(n):
        t = i / FREQ
        f = f0 + (f1 - f0) * (i / n)
        fase = (fase + f / FREQ) % 1.0
        onda = 1.0 if fase < 0.5 else -1.0
        if forma == "triangulo":
            onda = 4 * abs(fase - 0.5) - 1
        envolvente = min(1.0, t / 0.008) * (1 - i / n)
        muestras.append(onda * envolvente * volumen)
    return muestras


def mezclar(*pistas):
    """suma varias pistas, cada una con su retraso en segundos"""
    largo = max(int(r * FREQ) + len(p) for p, r in pistas)
    total = [0.0] * largo
    for p, r in pistas:
        inicio = int(r * FREQ)
        for i, v in enumerate(p):
            total[inicio + i] += v
    return total


def guardar(nombre, muestras):
    pico = max(abs(v) for v in muestras) or 1.0
    escala = 0.8 / pico if pico > 0.8 else 1.0
    with wave.open(os.path.join(SALIDA, nombre + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FREQ)
        w.writeframes(b"".join(struct.pack("<h", int(v * escala * 32767)) for v in muestras))
    print("listo:", nombre + ".wav", round(len(muestras) / FREQ, 2), "s")


def main():
    os.makedirs(SALIDA, exist_ok=True)
    # acierto: tres notas que suben (do, mi, sol) y una más aguda al final
    guardar("acierto", mezclar(
        (nota(523.3, 0.18), 0.0), (nota(659.3, 0.18), 0.08),
        (nota(784.0, 0.25), 0.16), (nota(1046.5, 0.35, "seno", 0.35), 0.24)))
    # error: un zumbido grave que baja
    guardar("error", mezclar(
        (deslizar(220, 140, 0.32), 0.0), (deslizar(165, 110, 0.32, "triangulo", 0.3), 0.0)))
    # recoger: dos notas rápidas y brillantes, como una moneda
    guardar("recoger", mezclar(
        (nota(987.8, 0.08, "cuadrada", 0.22, 10), 0.0), (nota(1318.5, 0.3, "cuadrada", 0.22, 9), 0.07)))
    # comodín: un destello de notas que suben rápido
    guardar("comodin", mezclar(*[(nota(f, 0.2, "seno", 0.35, 8), i * 0.045)
                                 for i, f in enumerate([784.0, 987.8, 1174.7, 1568.0])]))


if __name__ == "__main__":
    main()
