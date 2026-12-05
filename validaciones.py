"""Validaciones de datos y catálogos de la mesa de partes digital."""

TIPOS_TRAMITE = [
    "Licencia de funcionamiento",
    "Certificado de numeración",
    "Constancia de no adeudo tributario",
    "Acceso a la información pública",
    "Solicitud general / otros",
]

AREAS_DESTINO = [
    "Gerencia de Desarrollo Económico",
    "Gerencia de Desarrollo Urbano",
    "Gerencia de Administración Tributaria",
    "Secretaría General",
]

ESTADO_INICIAL = "Registrado"

DIGITOS = "0123456789"


def solo_digitos(texto):
    """Devuelve True si el texto no está vacío y todos sus caracteres son dígitos."""
    if len(texto) == 0:
        return False
    for caracter in texto:
        if caracter not in DIGITOS:
            return False
    return True


def validar_opcion_numerica(valor, minimo, maximo):
    """Devuelve True si el texto es un entero entre minimo y maximo."""
    if not solo_digitos(valor):
        return False
    numero = int(valor)
    return minimo <= numero <= maximo


def validar_nombres(valor):
    """Solo letras y espacios, con al menos una letra."""
    valor = valor.strip()
    if len(valor) == 0:
        return False
    hay_letra = False
    for caracter in valor:
        if caracter.isalpha():
            hay_letra = True
        elif caracter != " ":
            return False
    return hay_letra


def validar_correo(valor):
    """Contiene una sola '@' y un '.' después de ella, sin espacios."""
    if len(valor) == 0 or " " in valor:
        return False
    if valor.count("@") != 1:
        return False
    posicion = valor.find("@")
    if posicion == 0:
        return False
    despues = valor[posicion + 1:]
    punto = despues.find(".")
    return punto > 0 and not despues.endswith(".")


def validar_asunto(valor):
    """No vacío y sin el carácter separador '|'."""
    return len(valor.strip()) > 0 and "|" not in valor


def validar_folios(valor):
    """Entero mayor que 0."""
    return solo_digitos(valor) and int(valor) > 0


def validar_codigo(valor):
    """Formato EXP-0001."""
    return (len(valor) == 8 and valor[0:4] == "EXP-"
            and solo_digitos(valor[4:]))


def validar_campo(campo, valor):
    """Valida un valor según la regla de su campo. Devuelve True o False."""
    if campo == "dni":
        return solo_digitos(valor) and len(valor) == 8
    if campo == "nombres":
        return validar_nombres(valor)
    if campo == "telefono":
        return solo_digitos(valor) and len(valor) == 9 and valor[0] == "9"
    if campo == "correo":
        return validar_correo(valor)
    if campo == "tipo":
        return validar_opcion_numerica(valor, 1, len(TIPOS_TRAMITE))
    if campo == "asunto":
        return validar_asunto(valor)
    if campo == "folios":
        return validar_folios(valor)
    if campo == "area":
        return validar_opcion_numerica(valor, 1, len(AREAS_DESTINO))
    if campo == "opcion":
        return validar_opcion_numerica(valor, 0, 5)
    if campo == "codigo":
        return validar_codigo(valor)
    return False
