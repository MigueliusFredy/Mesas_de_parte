"""Persistencia de expedientes en un archivo de texto (campos separados por '|')."""
import os

ARCHIVO = "expedientes.txt"
SEPARADOR = "|"
NUM_CAMPOS = 11


def guardar_archivo(datos, ruta=ARCHIVO):
    """Escribe una línea por expediente. Devuelve la cantidad guardada."""
    total = len(datos[0])
    with open(ruta, "w", encoding="utf-8") as archivo:
        for i in range(total):
            campos = []
            for k in range(NUM_CAMPOS):
                campos.append(datos[k][i])
            archivo.write(SEPARADOR.join(campos) + "\n")
    return total


def cargar_archivo(datos, ruta=ARCHIVO):
    """Carga los expedientes del archivo en los arreglos paralelos.

    Si el archivo no existe, no hace nada (el sistema inicia vacío).
    Las líneas con un número de campos distinto de 11 se ignoran.
    Devuelve la cantidad de expedientes cargados.
    """
    if not os.path.exists(ruta):
        return 0
    cargados = 0
    with open(ruta, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            campos = linea.rstrip("\n").split(SEPARADOR)
            if len(campos) != NUM_CAMPOS:
                continue
            for k in range(NUM_CAMPOS):
                datos[k].append(campos[k])
            cargados += 1
    return cargados
