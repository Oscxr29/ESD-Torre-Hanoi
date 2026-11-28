# app.py: servidor web con Flask para la Torre de Hanói
import webbrowser
from flask import Flask, render_template, request, jsonify

# Importamos exactamente la lógica ya construida (sin modificarla)
from reglas import (
    crear_juego,
    mover_disco,
    hay_victoria,
    minimo_teorico,
    validar_estado_juego,
)
from solucion import resolver
from temas import TEMAS

app = Flask(__name__)

# Estado predeterminado de la página inicial. Las jugadas usan el estado enviado por el navegador.
estado = {
    "juego": crear_juego(3),
    "tema": "navidad_noche"
}

def obtener_cantidad_json(datos):
    if not isinstance(datos, dict) or "discos" not in datos:
        return None
    cantidad = datos["discos"]
    if isinstance(cantidad, bool) or not isinstance(cantidad, int):
        return None
    if cantidad < 3 or cantidad > 8:
        return None
    return cantidad

def respuesta_error(mensaje, codigo=400):
    return jsonify({"valido": False, "motivo": mensaje}), codigo

@app.route("/")
def index():
    """Sirve la página web principal del juego."""
    return render_template("index.html")

@app.route("/api/estado", methods=["GET"])
def obtener_estado():
    """Devuelve el estado actual de la partida, torres y métricas."""
    j = estado["juego"]
    return jsonify({
        "discos": j["discos"],
        "torres": j["torres"],
        "movimientos": j["movimientos"],
        "minimo": minimo_teorico(j["discos"]),
        "victoria": hay_victoria(j),
        "tema": estado["tema"]
    })

@app.route("/api/iniciar", methods=["POST"])
def iniciar():
    """Reinicia la partida con la cantidad de discos seleccionada (3 a 8)."""
    datos = request.get_json(silent=True)
    discos = obtener_cantidad_json(datos)
    if discos is None:
        return respuesta_error("La cantidad de discos debe ser un entero entre 3 y 8.")
    j = crear_juego(discos)
    return jsonify({
        "discos": j["discos"],
        "torres": j["torres"],
        "movimientos": j["movimientos"],
        "minimo": minimo_teorico(j["discos"]),
        "victoria": False
    })

@app.route("/api/mover", methods=["POST"])
def mover():
    """Valida y ejecuta un movimiento de disco entre torres usando reglas.py."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return respuesta_error("La solicitud debe contener datos JSON.")

    origen = datos.get("origen")
    destino = datos.get("destino")
    if isinstance(origen, bool) or not isinstance(origen, int):
        return respuesta_error("El indice de origen debe ser un entero.")
    if isinstance(destino, bool) or not isinstance(destino, int):
        return respuesta_error("El indice de destino debe ser un entero.")
    if origen < 0 or origen > 2 or destino < 0 or destino > 2:
        return respuesta_error("Esa torre no existe. Usa 1, 2 o 3.")
    if "juego" not in datos:
        return respuesta_error("Falta el estado de la partida.")

    valido_estado, motivo_estado = validar_estado_juego(datos["juego"])
    if not valido_estado:
        return respuesta_error(motivo_estado)

    j = {
        "discos": datos["juego"]["discos"],
        "torres": [list(torre) for torre in datos["juego"]["torres"]],
        "movimientos": datos["juego"]["movimientos"],
    }

    valido, motivo = mover_disco(j, origen, destino)
    return jsonify({
        "valido": valido,
        "motivo": motivo,
        "torres": j["torres"],
        "movimientos": j["movimientos"],
        "minimo": minimo_teorico(j["discos"]),
        "victoria": hay_victoria(j)
    })

@app.route("/api/resolver", methods=["POST"])
def resolver_hanoi():
    """Calcula y devuelve los pasos óptimos usando recursión (solucion.py)."""
    datos = request.get_json(silent=True)
    discos = obtener_cantidad_json(datos)
    if discos is None:
        return respuesta_error("La cantidad de discos debe ser un entero entre 3 y 8.")
    pasos = []
    resolver(discos, 0, 2, 1, pasos)
    return jsonify({"pasos": pasos, "total": len(pasos)})

@app.route("/api/temas", methods=["GET"])
def obtener_temas():
    """Devuelve los temas visuales disponibles."""
    return jsonify(TEMAS)

if __name__ == "__main__":
    puerto = 5000
    print(f"Servidor activo en: http://localhost:{puerto}")
    webbrowser.open(f"http://localhost:{puerto}")
    app.run(port=puerto, debug=False)
