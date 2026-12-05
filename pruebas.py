"""Casos de prueba de la mesa de partes digital.

Ejecutar con:  python pruebas.py -v
"""
import os
import tempfile
import unittest

from validaciones import validar_campo
from registro import (crear_datos, agregar_expediente, total_expedientes,
                      generar_codigo, CODIGO, DNI, NOMBRES, ESTADO)
from busqueda import buscar_expediente
from ordenamiento import ordenar_expedientes
from archivos import guardar_archivo, cargar_archivo


def datos_con_tres():
    """Tres expedientes de ejemplo."""
    datos = crear_datos()
    agregar_expediente(datos, "45678912", "Rosa Quispe Huamán", "987654321",
                       "rosa@correo.com", "1", "Solicitud de licencia para bodega", "5", "1")
    agregar_expediente(datos, "12345678", "Luis Pérez Ramos", "912345678",
                       "luis@mail.pe", "2", "Certificado de numeración", "3", "2")
    agregar_expediente(datos, "87654321", "Ana Ñahui Díaz", "999888777",
                       "ana@muni.gob.pe", "4", "Acceso a información", "1", "4")
    return datos


class PruebasValidacion(unittest.TestCase):
    def test_P01_dni_valido(self):
        self.assertTrue(validar_campo("dni", "45678912"))

    def test_P02_dni_invalido(self):
        for malo in ["4567891", "456789123", "4567891a", "", "        "]:
            self.assertFalse(validar_campo("dni", malo), malo)

    def test_P03_telefono(self):
        self.assertTrue(validar_campo("telefono", "987654321"))
        for malo in ["887654321", "98765432", "9876543210", "98765432a"]:
            self.assertFalse(validar_campo("telefono", malo), malo)

    def test_P04_correo(self):
        self.assertTrue(validar_campo("correo", "rosa@correo.com"))
        for malo in ["rosacorreo.com", "rosa@correo", "@correo.com",
                     "rosa@@correo.com", "ro sa@correo.com", "rosa@correo."]:
            self.assertFalse(validar_campo("correo", malo), malo)

    def test_P05_nombres_asunto_folios(self):
        self.assertTrue(validar_campo("nombres", "Rosa Quispe Huamán"))
        self.assertFalse(validar_campo("nombres", "Rosa123"))
        self.assertFalse(validar_campo("nombres", "   "))
        self.assertTrue(validar_campo("asunto", "Solicitud de licencia"))
        self.assertFalse(validar_campo("asunto", "uno|dos"))
        self.assertFalse(validar_campo("asunto", ""))
        self.assertTrue(validar_campo("folios", "5"))
        self.assertFalse(validar_campo("folios", "0"))
        self.assertFalse(validar_campo("folios", "-3"))
        self.assertFalse(validar_campo("folios", "abc"))

    def test_P06_catalogos_y_menu(self):
        self.assertTrue(validar_campo("tipo", "5"))
        self.assertFalse(validar_campo("tipo", "6"))
        self.assertTrue(validar_campo("area", "4"))
        self.assertFalse(validar_campo("area", "0"))
        self.assertTrue(validar_campo("opcion", "0"))
        self.assertFalse(validar_campo("opcion", "9"))


class PruebasRegistro(unittest.TestCase):
    def test_P07_codigo_estado_y_unicidad(self):
        datos = datos_con_tres()
        self.assertEqual(total_expedientes(datos), 3)
        self.assertEqual(datos[CODIGO], ["EXP-0001", "EXP-0002", "EXP-0003"])
        self.assertEqual(len(set(datos[CODIGO])), 3)
        self.assertEqual(datos[ESTADO][0], "Registrado")
        self.assertEqual(generar_codigo(9), "EXP-0010")


class PruebasBusqueda(unittest.TestCase):
    def test_P08_buscar_existente(self):
        datos = datos_con_tres()
        self.assertEqual(buscar_expediente(datos, "EXP-0002"), 1)
        self.assertEqual(datos[NOMBRES][1], "Luis Pérez Ramos")

    def test_P09_buscar_inexistente_y_vacio(self):
        datos = datos_con_tres()
        self.assertEqual(buscar_expediente(datos, "EXP-0099"), -1)
        self.assertEqual(buscar_expediente(crear_datos(), "EXP-0001"), -1)


class PruebasOrdenamiento(unittest.TestCase):
    def test_P10_ordenar_desordenado_mantiene_datos_juntos(self):
        datos = datos_con_tres()
        # Se invierte el orden de los 11 arreglos a la vez
        for k in range(11):
            datos[k].reverse()
        self.assertEqual(datos[CODIGO][0], "EXP-0003")
        ordenar_expedientes(datos)
        self.assertEqual(datos[CODIGO], ["EXP-0001", "EXP-0002", "EXP-0003"])
        # El DNI debe seguir pegado a su código
        self.assertEqual(datos[DNI], ["45678912", "12345678", "87654321"])

    def test_P11_ordenar_casos_borde(self):
        vacio = crear_datos()
        ordenar_expedientes(vacio)  # no debe fallar
        uno = crear_datos()
        agregar_expediente(uno, "45678912", "Rosa Quispe", "987654321",
                           "rosa@correo.com", "1", "Asunto", "1", "1")
        ordenar_expedientes(uno)
        self.assertEqual(uno[CODIGO], ["EXP-0001"])


class PruebasArchivos(unittest.TestCase):
    def test_P12_guardar_y_cargar(self):
        datos = datos_con_tres()
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "expedientes.txt")
            self.assertEqual(guardar_archivo(datos, ruta), 3)
            nuevos = crear_datos()
            self.assertEqual(cargar_archivo(nuevos, ruta), 3)
            self.assertEqual(nuevos, datos)  # incluye tildes y la Ñ

    def test_P13_archivo_inexistente_inicia_vacio(self):
        datos = crear_datos()
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "no_existe.txt")
            self.assertEqual(cargar_archivo(datos, ruta), 0)
        self.assertEqual(total_expedientes(datos), 0)

    def test_P14_linea_corrupta_se_ignora(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = os.path.join(carpeta, "expedientes.txt")
            with open(ruta, "w", encoding="utf-8") as f:
                f.write("linea|incompleta\n")
            datos = crear_datos()
            self.assertEqual(cargar_archivo(datos, ruta), 0)


if __name__ == "__main__":
    unittest.main()
