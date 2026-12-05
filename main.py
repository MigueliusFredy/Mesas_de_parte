"""Mesa de partes digital - programa principal."""
from validaciones import validar_campo
from registro import (crear_datos, registrar_expediente, listar_expedientes,
                      mostrar_expediente, total_expedientes)
from busqueda import buscar_expediente
from ordenamiento import ordenar_expedientes
from archivos import guardar_archivo, cargar_archivo, ARCHIVO


def mostrar_menu():
    """Muestra el menú y devuelve la opción elegida (validada)."""
    print("\n===== MESA DE PARTES DIGITAL =====")
    print("1. Registrar expediente")
    print("2. Buscar expediente por código")
    print("3. Ordenar expedientes por código")
    print("4. Listar expedientes")
    print("5. Guardar en archivo")
    print("0. Salir")
    opcion = input("Elija una opción: ").strip()
    if not validar_campo("opcion", opcion):
        print("Opción no válida.")
        return -1
    return int(opcion)


def consultar_expediente(datos):
    codigo = input("Código a buscar (ej. EXP-0001): ").strip().upper()
    if not validar_campo("codigo", codigo):
        print("Formato de código no válido (use EXP-0001).")
        return
    posicion = buscar_expediente(datos, codigo)
    if posicion == -1:
        print("Expediente no encontrado.")
    else:
        print("\n--- Expediente encontrado ---")
        mostrar_expediente(datos, posicion)


def main():
    datos = crear_datos()
    cargados = cargar_archivo(datos)
    print("Expedientes cargados desde el archivo:", cargados)
    opcion = -1
    while opcion != 0:
        opcion = mostrar_menu()
        if opcion == 1:
            registrar_expediente(datos)
        elif opcion == 2:
            consultar_expediente(datos)
        elif opcion == 3:
            ordenar_expedientes(datos)
            print("Expedientes ordenados por código.")
        elif opcion == 4:
            listar_expedientes(datos)
        elif opcion == 5:
            guardar_archivo(datos)
            print("Datos guardados en", ARCHIVO)
    guardar_archivo(datos)
    print("Datos guardados (" + str(total_expedientes(datos)) + " expedientes). Hasta pronto.")


if __name__ == "__main__":
    main()
