"""Interfaz gráfica (tkinter) de la mesa de partes digital.

Reutiliza los mismos módulos que la versión de consola: la lógica (validar,
registrar, buscar, ordenar, guardar y cargar) no se repite, solo cambia la
forma de pedir y mostrar los datos.
"""
import tkinter as tk
from tkinter import ttk, messagebox

from validaciones import validar_campo, TIPOS_TRAMITE, AREAS_DESTINO
from registro import (crear_datos, agregar_expediente, total_expedientes,
                      ETIQUETAS, CODIGO, DNI, NOMBRES, TIPO, AREA, ESTADO, FECHA)
from busqueda import buscar_expediente
from ordenamiento import ordenar_expedientes
from archivos import guardar_archivo, cargar_archivo, ARCHIVO

# Mensaje de ayuda que se muestra cuando un campo es inválido
MENSAJES_ERROR = {
    "dni": "Debe tener 8 dígitos.",
    "nombres": "Solo letras y espacios.",
    "telefono": "9 dígitos que empiezan con 9.",
    "correo": "Debe tener @ y un punto después.",
    "tipo": "Elija un tipo de trámite.",
    "asunto": "No vacío y sin el carácter |",
    "folios": "Entero mayor que 0.",
    "area": "Elija un área destino.",
}


class MesaDePartes(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mesa de Partes Digital")
        self.geometry("1280x700")
        self.minsize(1180, 680)

        # Barra de estado (se crea primero para que ocupe todo el ancho inferior)
        self.estado = tk.StringVar()
        ttk.Label(self, textvariable=self.estado, relief="sunken", anchor="w").pack(
            side="bottom", fill="x")

        # Los 11 arreglos paralelos (misma estructura que en consola)
        self.datos = crear_datos()
        cargados = cargar_archivo(self.datos)

        self.entradas = {}     # campo -> variable de texto
        self.etiquetas_error = {}  # campo -> etiqueta roja de error

        self.crear_formulario()
        self.crear_panel_derecho()
        self.refrescar_tabla()
        self.estado.set("Expedientes cargados desde el archivo: " + str(cargados))

        # Al cerrar la ventana se guardan los datos
        self.protocol("WM_DELETE_WINDOW", self.salir)

    # ------------------------------------------------------------------
    # Construcción de la ventana
    # ------------------------------------------------------------------
    def crear_formulario(self):
        marco = ttk.LabelFrame(self, text=" Registrar expediente ", padding=10)
        marco.pack(side="left", fill="y", padx=(10, 5), pady=10)

        campos = [("dni", "DNI"), ("nombres", "Nombres y apellidos"),
                  ("telefono", "Teléfono"), ("correo", "Correo electrónico"),
                  ("tipo", "Tipo de trámite"), ("asunto", "Asunto"),
                  ("folios", "Número de folios"), ("area", "Área destino")]

        for campo, texto in campos:
            ttk.Label(marco, text=texto).pack(anchor="w")
            variable = tk.StringVar()
            self.entradas[campo] = variable
            if campo == "tipo":
                ttk.Combobox(marco, textvariable=variable, values=TIPOS_TRAMITE,
                             state="readonly", width=34).pack(anchor="w")
            elif campo == "area":
                ttk.Combobox(marco, textvariable=variable, values=AREAS_DESTINO,
                             state="readonly", width=34).pack(anchor="w")
            else:
                ttk.Entry(marco, textvariable=variable, width=36).pack(anchor="w")
            error = ttk.Label(marco, text="", foreground="#b00020")
            error.pack(anchor="w", pady=(0, 4))
            self.etiquetas_error[campo] = error

        botones = ttk.Frame(marco)
        botones.pack(fill="x", pady=(8, 0))
        ttk.Button(botones, text="Registrar", command=self.registrar).pack(side="left")
        ttk.Button(botones, text="Limpiar", command=self.limpiar_formulario).pack(side="left", padx=6)

    def crear_panel_derecho(self):
        panel = ttk.Frame(self)
        panel.pack(side="left", fill="both", expand=True, padx=(5, 10), pady=10)

        # Barra de búsqueda y acciones
        barra = ttk.Frame(panel)
        barra.pack(fill="x")
        ttk.Label(barra, text="Buscar por código:").pack(side="left")
        self.codigo_buscado = tk.StringVar()
        caja = ttk.Entry(barra, textvariable=self.codigo_buscado, width=14)
        caja.pack(side="left", padx=6)
        caja.bind("<Return>", lambda evento: self.buscar())
        ttk.Button(barra, text="Buscar", command=self.buscar).pack(side="left")
        ttk.Button(barra, text="Guardar", command=self.guardar).pack(side="right")
        ttk.Button(barra, text="Ordenar por código", command=self.ordenar).pack(side="right", padx=6)

        # Tabla de expedientes (un renglón por expediente)
        columnas = ("codigo", "dni", "nombres", "tipo", "area", "estado", "fecha")
        titulos = ("Código", "DNI", "Nombres", "Tipo de trámite", "Área destino", "Estado", "Fecha")
        anchos = (80, 80, 160, 170, 170, 85, 85)
        self.tabla = ttk.Treeview(panel, columns=columnas, show="headings", height=8)
        for columna, titulo, ancho in zip(columnas, titulos, anchos):
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(columna, width=ancho, anchor="w")
        self.tabla.pack(fill="both", expand=True, pady=8)
        self.tabla.bind("<<TreeviewSelect>>", self.al_seleccionar)

        # Detalle del expediente seleccionado (los 11 datos)
        detalle = ttk.LabelFrame(panel, text=" Detalle del expediente ", padding=8)
        detalle.pack(fill="x")
        self.texto_detalle = tk.Text(detalle, height=11, state="disabled", wrap="word")
        self.texto_detalle.pack(fill="x")

    # ------------------------------------------------------------------
    # Acciones
    # ------------------------------------------------------------------
    def registrar(self):
        # Para tipo y área, la opción (1..n) es la posición en el catálogo + 1
        valores = {}
        for campo, variable in self.entradas.items():
            valores[campo] = variable.get().strip()
        if valores["tipo"] in TIPOS_TRAMITE:
            valores["tipo"] = str(TIPOS_TRAMITE.index(valores["tipo"]) + 1)
        if valores["area"] in AREAS_DESTINO:
            valores["area"] = str(AREAS_DESTINO.index(valores["area"]) + 1)

        hay_error = False
        for campo in valores:
            if validar_campo(campo, valores[campo]):
                self.etiquetas_error[campo].config(text="")
            else:
                self.etiquetas_error[campo].config(text=MENSAJES_ERROR[campo])
                hay_error = True
        if hay_error:
            self.estado.set("No se registró: corrija los campos marcados en rojo.")
            return

        codigo = agregar_expediente(
            self.datos, valores["dni"], valores["nombres"], valores["telefono"],
            valores["correo"], valores["tipo"], valores["asunto"],
            valores["folios"], valores["area"])
        self.limpiar_formulario()
        self.refrescar_tabla()
        self.estado.set("Expediente registrado. Código de seguimiento: " + codigo)
        messagebox.showinfo("Expediente registrado",
                            "Código de seguimiento: " + codigo)

    def limpiar_formulario(self):
        for campo in self.entradas:
            self.entradas[campo].set("")
            self.etiquetas_error[campo].config(text="")

    def buscar(self):
        codigo = self.codigo_buscado.get().strip().upper()
        if not validar_campo("codigo", codigo):
            messagebox.showwarning("Código no válido",
                                   "Use el formato EXP-0001.")
            return
        posicion = buscar_expediente(self.datos, codigo)
        if posicion == -1:
            self.estado.set("Expediente " + codigo + " no encontrado.")
            messagebox.showinfo("Búsqueda", "Expediente no encontrado.")
            return
        # La posición en el arreglo coincide con el renglón de la tabla
        identificador = self.tabla.get_children()[posicion]
        self.tabla.selection_set(identificador)
        self.tabla.see(identificador)
        self.estado.set("Expediente " + codigo + " encontrado.")

    def ordenar(self):
        ordenar_expedientes(self.datos)
        self.refrescar_tabla()
        self.estado.set("Expedientes ordenados por código.")

    def guardar(self):
        guardar_archivo(self.datos)
        self.estado.set("Datos guardados en " + ARCHIVO)

    def salir(self):
        guardar_archivo(self.datos)
        self.destroy()

   
    def refrescar_tabla(self):
        for renglon in self.tabla.get_children():
            self.tabla.delete(renglon)
        for i in range(total_expedientes(self.datos)):
            self.tabla.insert("", "end", values=(
                self.datos[CODIGO][i], self.datos[DNI][i], self.datos[NOMBRES][i],
                self.datos[TIPO][i], self.datos[AREA][i], self.datos[ESTADO][i],
                self.datos[FECHA][i]))
        self.mostrar_detalle(-1)

    def al_seleccionar(self, evento):
        seleccion = self.tabla.selection()
        if len(seleccion) > 0:
            self.mostrar_detalle(self.tabla.index(seleccion[0]))

    def mostrar_detalle(self, posicion):
        self.texto_detalle.config(state="normal")
        self.texto_detalle.delete("1.0", "end")
        if posicion >= 0:
            for k in range(11):
                self.texto_detalle.insert("end", ETIQUETAS[k] + ": " + self.datos[k][posicion] + "\n")
        else:
            self.texto_detalle.insert("end", "Seleccione o busque un expediente para ver sus 11 datos.")
        self.texto_detalle.config(state="disabled")


if __name__ == "__main__":
    MesaDePartes().mainloop()
