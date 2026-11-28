# reglas.py: estado del juego y reglas de Hanoi
from torres import push, pop, tope, crear_torres

def crear_juego(cantidad_discos):
    if isinstance(cantidad_discos, bool) or not isinstance(cantidad_discos, int):
        raise ValueError("La cantidad de discos debe ser un entero.")
    if cantidad_discos < 3 or cantidad_discos > 8:
        raise ValueError("La cantidad de discos debe estar entre 3 y 8.")
    return {"discos": cantidad_discos,
            "torres": crear_torres(cantidad_discos),
            "movimientos": 0}

def minimo_teorico(cantidad_discos):
    if isinstance(cantidad_discos, bool) or not isinstance(cantidad_discos, int):
        raise ValueError("La cantidad de discos debe ser un entero.")
    if cantidad_discos < 3 or cantidad_discos > 8:
        raise ValueError("La cantidad de discos debe estar entre 3 y 8.")
    return 2 ** cantidad_discos - 1

def validar_movimiento(juego, origen, destino):
    if isinstance(origen, bool) or not isinstance(origen, int):
        return (False, "El indice de origen debe ser un entero.")
    if isinstance(destino, bool) or not isinstance(destino, int):
        return (False, "El indice de destino debe ser un entero.")
    if not isinstance(juego, dict) or "torres" not in juego:
        return (False, "El estado del juego no es valido.")
    torres = juego["torres"]
    if origen < 0 or origen > 2 or destino < 0 or destino > 2:
        return (False, "Esa torre no existe. Usa 1, 2 o 3.")
    if origen == destino:
        return (False, "El origen y el destino son la misma torre.")
    disco = tope(torres[origen])
    if disco is None:
        return (False, "La torre de origen esta vacia, no hay disco que mover.")
    encima = tope(torres[destino])
    if encima is not None and disco > encima:
        return (False, f"No puedes poner el disco {disco} sobre el disco {encima}, que es mas pequeño.")
    return (True, "")

def mover_disco(juego, origen, destino):
    valido, motivo = validar_movimiento(juego, origen, destino)
    if valido:
        push(juego["torres"][destino], pop(juego["torres"][origen]))
        juego["movimientos"] += 1
    return (valido, motivo)

def hay_victoria(juego):
    if not isinstance(juego, dict):
        return False
    n = juego.get("discos")
    torres = juego.get("torres")
    if isinstance(n, bool) or not isinstance(n, int) or n < 3 or n > 8:
        return False
    if not isinstance(torres, list) or len(torres) != 3:
        return False
    destino = torres[2]
    if not isinstance(destino, list) or len(destino) != n:
        return False
    if torres[0] or torres[1]:
        return False
    if destino != list(range(n, 0, -1)):
        return False
    return True

def validar_estado_juego(juego):
    """Valida el estado enviado por el navegador sin compartir partidas."""
    if not isinstance(juego, dict):
        return (False, "El estado del juego no es valido.")

    n = juego.get("discos")
    torres = juego.get("torres")
    movimientos = juego.get("movimientos")

    if isinstance(n, bool) or not isinstance(n, int) or n < 3 or n > 8:
        return (False, "La cantidad de discos debe ser un entero entre 3 y 8.")
    if not isinstance(torres, list) or len(torres) != 3:
        return (False, "El estado debe contener exactamente tres torres.")
    if isinstance(movimientos, bool) or not isinstance(movimientos, int) or movimientos < 0:
        return (False, "El contador de movimientos no es valido.")

    encontrados = []
    for torre in torres:
        if not isinstance(torre, list):
            return (False, "Cada torre debe contener una pila valida.")
        ultimo = n + 1
        for disco in torre:
            if isinstance(disco, bool) or not isinstance(disco, int):
                return (False, "Todos los discos deben ser enteros.")
            if disco < 1 or disco > n:
                return (False, "Existe un disco fuera del rango permitido.")
            if disco >= ultimo:
                return (False, "Los discos de una torre no estan correctamente ordenados.")
            ultimo = disco
            encontrados.append(disco)

    if len(encontrados) != n or sorted(encontrados) != list(range(1, n + 1)):
        return (False, "El estado debe contener todos los discos sin duplicados.")
    return (True, "")