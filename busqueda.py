"""Búsqueda de expedientes por código."""


def buscar_expediente(datos, codigo):
    """Búsqueda secuencial en el arreglo de códigos (datos[0]).

    Devuelve la posición del expediente o -1 si no existe.
    En el peor caso realiza n comparaciones.
    """
    codigos = datos[0]
    for i in range(len(codigos)):
        if codigos[i] == codigo:
            return i
    return -1
