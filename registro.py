"""Registro, visualización y listado de expedientes.

Los datos se guardan en 11 arreglos paralelos agrupados en la lista `datos`:
la posición i de cada arreglo corresponde al mismo expediente.
"""
from datetime import date

from validaciones import (TIPOS_TRAMITE, AREAS_DESTINO, ESTADO_INICIAL,
                          validar_campo)

# Posición de cada arreglo dentro de `datos`
CODIGO, DNI, NOMBRES, TELEFONO, CORREO, TIPO, ASUNTO, FOLIOS, AREA, ESTADO, FECHA = range(11)

ETIQUETAS = ["Código", "DNI", "Nombres", "Teléfono", "Correo", "Tipo de trámite",
             "Asunto", "Folios", "Área destino", "Estado", "Fecha de registro"]


def crear_datos():
    """Crea los 11 arreglos paralelos vacíos."""
    datos = []
    for _ in range(11):
        datos.append([])
    return datos


def total_expedientes(datos):
    return len(datos[CODIGO])


def generar_codigo(total):
    """Genera el siguiente código: EXP-0001, EXP-0002, ..."""
    return "EXP-" + str(total + 1).zfill(4)


def fecha_actual():
    """Fecha del sistema en formato DD/MM/AAAA."""
    return date.today().strftime("%d/%m/%Y")


def agregar_expediente(datos, dni, nombres, telefono, correo, tipo, asunto,
                       folios, area):
    """Agrega un expediente ya validado. `tipo` y `area` son opciones 1..n.

    Genera el código, la fecha y el estado inicial. Devuelve el código.
    """
    codigo = generar_codigo(total_expedientes(datos))
    datos[CODIGO].append(codigo)
    datos[DNI].append(dni)
    datos[NOMBRES].append(nombres.strip())
    datos[TELEFONO].append(telefono)
    datos[CORREO].append(correo)
    datos[TIPO].append(TIPOS_TRAMITE[int(tipo) - 1])
    datos[ASUNTO].append(asunto.strip())
    datos[FOLIOS].append(str(int(folios)))
    datos[AREA].append(AREAS_DESTINO[int(area) - 1])
    datos[ESTADO].append(ESTADO_INICIAL)
    datos[FECHA].append(fecha_actual())
    return codigo


def pedir_dato(mensaje, campo):
    """Pide un dato hasta que sea válido."""
    while True:
        valor = input(mensaje).strip()
        if validar_campo(campo, valor):
            return valor
        print("  Error: dato inválido para", campo, "- intente de nuevo.")


def mostrar_catalogo(titulo, catalogo):
    print(titulo)
    for i in range(len(catalogo)):
        print("  " + str(i + 1) + ". " + catalogo[i])


def registrar_expediente(datos):
    """Pide los 8 datos con validación y registra el expediente."""
    print("\n--- Registrar expediente ---")
    dni = pedir_dato("DNI (8 dígitos): ", "dni")
    nombres = pedir_dato("Nombres y apellidos: ", "nombres")
    telefono = pedir_dato("Teléfono (9 dígitos, empieza con 9): ", "telefono")
    correo = pedir_dato("Correo electrónico: ", "correo")
    mostrar_catalogo("Tipo de trámite:", TIPOS_TRAMITE)
    tipo = pedir_dato("Opción de tipo (1-5): ", "tipo")
    asunto = pedir_dato("Asunto: ", "asunto")
    folios = pedir_dato("Número de folios: ", "folios")
    mostrar_catalogo("Área destino:", AREAS_DESTINO)
    area = pedir_dato("Opción de área (1-4): ", "area")
    codigo = agregar_expediente(datos, dni, nombres, telefono, correo, tipo,
                                asunto, folios, area)
    print("Expediente registrado. Código de seguimiento:", codigo)
    return codigo


def mostrar_expediente(datos, posicion):
    """Muestra los 11 datos del expediente en la posición indicada."""
    for k in range(11):
        print("  " + ETIQUETAS[k] + ": " + datos[k][posicion])


def listar_expedientes(datos):
    """Muestra una línea por expediente."""
    total = total_expedientes(datos)
    if total == 0:
        print("No hay expedientes registrados.")
        return
    print("\n--- Expedientes registrados (" + str(total) + ") ---")
    for i in range(total):
        print(datos[CODIGO][i] + " | " + datos[DNI][i] + " | " + datos[NOMBRES][i]
              + " | " + datos[TIPO][i] + " | " + datos[AREA][i] + " | "
              + datos[ESTADO][i] + " | " + datos[FECHA][i])
