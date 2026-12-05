"""Ordenamiento de expedientes por código."""


def ordenar_expedientes(datos):
    """Método de burbuja sobre el arreglo de códigos (datos[0]).

    Cuando dos códigos están desordenados se intercambian los 11 arreglos
    paralelos, para que los datos de cada expediente permanezcan juntos.
    Como los códigos tienen 4 dígitos con ceros a la izquierda, el orden
    alfabético coincide con el numérico. Peor caso: del orden de n^2.
    """
    codigos = datos[0]
    n = len(codigos)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if codigos[j] > codigos[j + 1]:
                for k in range(len(datos)):
                    auxiliar = datos[k][j]
                    datos[k][j] = datos[k][j + 1]
                    datos[k][j + 1] = auxiliar
