import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re
from datetime import datetime


# Error propio para los mensajes del banco
class ErrorBanco(Exception):
    pass


# =====================================================
# BASE DE DATOS
# =====================================================
class BaseDatos:

    def __init__(self, archivo="banco.db"):
        # Crear o conectar con la base de datos
        self.conexion = sqlite3.connect(archivo)
        self.cursor = self.conexion.cursor()
        self.conexion.execute("PRAGMA foreign_keys = ON")
        self.crear_tablas()

    # CREAR TABLAS
    def crear_tablas(self):

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cuentas(
                numero TEXT PRIMARY KEY,
                titular TEXT NOT NULL,
                saldo REAL NOT NULL
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS movimientos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_cuenta TEXT NOT NULL,
                tipo TEXT NOT NULL,
                importe REAL NOT NULL,
                saldo REAL NOT NULL,
                fecha TEXT NOT NULL,
                FOREIGN KEY (numero_cuenta) REFERENCES cuentas(numero)
            )
        """)

        self.conexion.commit()

    # CREAR CUENTA
    def crear_cuenta(self, titular):

        # El numero de cuenta es el ultimo + 1 (nunca se repite)
        self.cursor.execute(
            "SELECT COALESCE(MAX(CAST(numero AS INTEGER)), 0) + 1 FROM cuentas"
        )

        numero = str(self.cursor.fetchone()[0]).zfill(4)

        # La cuenta inicia con saldo en 0
        self.cursor.execute(
            "INSERT INTO cuentas VALUES (?, ?, ?)",
            (numero, titular, 0.0)
        )

        self.conexion.commit()

        return numero

    # BUSCAR CUENTA
    def buscar_cuenta(self, numero):

        self.cursor.execute(
            "SELECT numero, titular, saldo FROM cuentas WHERE numero = ?",
            (numero,)
        )

        return self.cursor.fetchone()

    # GUARDAR MOVIMIENTO (saldo y movimiento en una sola transaccion)
    def guardar_movimiento(self, numero, tipo, importe, nuevo_saldo):

        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")

        try:

            # Actualizar el saldo
            self.cursor.execute(
                "UPDATE cuentas SET saldo = ? WHERE numero = ?",
                (nuevo_saldo, numero)
            )

            # Guardar el movimiento
            self.cursor.execute(
                """
                INSERT INTO movimientos
                (numero_cuenta, tipo, importe, saldo, fecha)
                VALUES (?, ?, ?, ?, ?)
                """,
                (numero, tipo, importe, nuevo_saldo, fecha)
            )

            # Se guarda todo junto
            self.conexion.commit()

        except sqlite3.Error:

            # Si algo falla no se guarda nada
            self.conexion.rollback()
            raise ErrorBanco("No se pudo guardar la operación")

    # OBTENER MOVIMIENTOS
    def obtener_movimientos(self, numero):

        self.cursor.execute(
            """
            SELECT fecha, tipo, importe, saldo
            FROM movimientos
            WHERE numero_cuenta = ?
            ORDER BY id
            """,
            (numero,)
        )

        return self.cursor.fetchall()

    def cerrar(self):
        self.conexion.close()


# =====================================================
# REGLAS DEL BANCO
# =====================================================
class Banco:

    def __init__(self, base_datos):
        self.base_datos = base_datos

    # VALIDAR IMPORTE
    def validar_importe(self, texto):

        # Quitar espacios, $ y comas
        texto = texto.strip().replace("$", "").replace(",", "")

        # Solo numeros con maximo dos decimales
        if not re.fullmatch(r"\d+(\.\d{1,2})?", texto):
            raise ErrorBanco(
                "Importe inválido. Escriba un número positivo "
                "con máximo dos decimales."
            )

        importe = round(float(texto), 2)

        if importe <= 0:
            raise ErrorBanco("El importe debe ser mayor a $0.00")

        return importe

    # ABRIR CUENTA
    def abrir_cuenta(self, titular):

        # Quitar espacios de mas
        titular = " ".join(titular.split())
        palabras = titular.split(" ")

        # Comprobar nombre completo
        if len(palabras) < 2 or not titular.replace(" ", "").isalpha():
            raise ErrorBanco(
                "Escriba el nombre completo del titular "
                "(nombre y apellido, solo letras)."
            )

        numero = self.base_datos.crear_cuenta(titular)

        return self.base_datos.buscar_cuenta(numero)

    # BUSCAR CUENTA
    def buscar_cuenta(self, numero):

        numero = numero.strip()

        if numero == "":
            raise ErrorBanco("Escriba el número de cuenta.")

        # Si escribe 1 se busca como 0001
        if numero.isdigit():
            numero = numero.zfill(4)

        cuenta = self.base_datos.buscar_cuenta(numero)

        if cuenta is None:
            raise ErrorBanco("La cuenta " + numero + " no existe.")

        return cuenta

    # DEPOSITAR
    def depositar(self, numero, texto_importe):

        importe = self.validar_importe(texto_importe)
        cuenta = self.buscar_cuenta(numero)

        # Sumar al saldo
        nuevo_saldo = round(cuenta[2] + importe, 2)

        self.base_datos.guardar_movimiento(
            cuenta[0], "Depósito", importe, nuevo_saldo
        )

    # RETIRAR
    def retirar(self, numero, texto_importe):

        importe = self.validar_importe(texto_importe)
        cuenta = self.buscar_cuenta(numero)

        # Comprobar que alcance el saldo
        if importe > cuenta[2]:
            raise ErrorBanco(
                "Saldo insuficiente. Saldo disponible: $"
                + format(cuenta[2], ",.2f")
            )

        # Restar al saldo
        nuevo_saldo = round(cuenta[2] - importe, 2)

        self.base_datos.guardar_movimiento(
            cuenta[0], "Retiro", importe, nuevo_saldo
        )

    # HISTORIAL
    def historial(self, numero):
        return self.base_datos.obtener_movimientos(numero)


# =====================================================
# INTERFAZ
# =====================================================
class BancoApp:

    def __init__(self, ventana, banco):
        self.ventana = ventana
        self.banco = banco
        self.numero_actual = None

        self.ventana.title("Sistema bancario")
        self.ventana.geometry("1000x620")
        self.ventana.config(bg="#F5F7FB")

        # Estilo de la tabla
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(
            "Treeview",
            rowheight=32,
            font=("Arial", 11),
            background="white",
            fieldbackground="white",
            borderwidth=0
        )
        estilo.configure(
            "Treeview.Heading",
            background="#E2E8F3",
            font=("Arial", 10, "bold"),
            relief="flat",
            padding=(8, 7)
        )

        # -----------------------------
        # TÍTULO
        # -----------------------------
        tk.Label(
            self.ventana,
            text="Operaciones bancarias",
            font=("Arial", 22, "bold"),
            bg="#F5F7FB",
            fg="#1A2A44"
        ).pack(anchor="w", padx=25, pady=(15, 10))

        # -----------------------------
        # FRAME SUPERIOR
        # -----------------------------
        frame_superior = tk.Frame(self.ventana, bg="#F5F7FB")
        frame_superior.pack(fill="x", padx=25)
        frame_superior.columnconfigure(0, weight=1, uniform="mitad")
        frame_superior.columnconfigure(1, weight=1, uniform="mitad")

        # Abrir cuenta
        frame_abrir = tk.Frame(
            frame_superior,
            bg="white",
            highlightbackground="#C5CEDC",
            highlightthickness=1
        )
        frame_abrir.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(
            frame_abrir,
            text="Abrir cuenta",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#1A2A44"
        ).pack(anchor="w", padx=15, pady=(12, 4))

        tk.Label(
            frame_abrir,
            text="Nombre del titular",
            font=("Arial", 10),
            bg="white",
            fg="#1A2A44"
        ).pack(anchor="w", padx=15)

        self.txt_titular = tk.Entry(
            frame_abrir,
            font=("Arial", 12),
            relief="flat",
            highlightbackground="#C5CEDC",
            highlightcolor="#22529A",
            highlightthickness=1
        )
        self.txt_titular.pack(fill="x", padx=15, pady=(4, 8), ipady=5)

        tk.Button(
            frame_abrir,
            text="Crear cuenta",
            font=("Arial", 10, "bold"),
            bg="#22529A",
            fg="white",
            activebackground="#22529A",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=6,
            command=self.crear_cuenta
        ).pack(anchor="w", padx=15, pady=(0, 14))

        # Consultar cuenta
        frame_consultar = tk.Frame(
            frame_superior,
            bg="white",
            highlightbackground="#C5CEDC",
            highlightthickness=1
        )
        frame_consultar.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tk.Label(
            frame_consultar,
            text="Consultar cuenta",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#1A2A44"
        ).pack(anchor="w", padx=15, pady=(12, 4))

        tk.Label(
            frame_consultar,
            text="Número de cuenta",
            font=("Arial", 10),
            bg="white",
            fg="#1A2A44"
        ).pack(anchor="w", padx=15)

        frame_busqueda = tk.Frame(frame_consultar, bg="white")
        frame_busqueda.pack(fill="x", padx=15, pady=(4, 8))

        self.txt_numero = tk.Entry(
            frame_busqueda,
            font=("Arial", 12),
            relief="flat",
            highlightbackground="#C5CEDC",
            highlightcolor="#22529A",
            highlightthickness=1
        )
        self.txt_numero.pack(side="left", fill="x", expand=True, ipady=5)

        # El marco de color da el recuadro del botón
        borde_buscar = tk.Frame(frame_busqueda, bg="#C5CEDC", padx=1, pady=1)
        borde_buscar.pack(side="left", padx=(10, 0))

        tk.Button(
            borde_buscar,
            text="Buscar",
            font=("Arial", 10, "bold"),
            bg="#F5F7FB",
            fg="#1A2A44",
            activebackground="#F5F7FB",
            activeforeground="#1A2A44",
            relief="flat",
            bd=0,
            padx=14,
            pady=6,
            command=self.buscar
        ).pack()

        self.lbl_titular = tk.Label(
            frame_consultar,
            text="Titular: ",
            font=("Arial", 13, "bold"),
            bg="white",
            fg="#1A2A44"
        )
        self.lbl_titular.pack(anchor="w", padx=15, pady=(0, 14))

        # -----------------------------
        # FRAME DE OPERACIONES
        # -----------------------------
        frame_operar = tk.Frame(
            self.ventana,
            bg="white",
            highlightbackground="#C5CEDC",
            highlightthickness=1
        )
        frame_operar.pack(fill="x", padx=25, pady=12)

        frame_saldo = tk.Frame(frame_operar, bg="white")
        frame_saldo.grid(row=0, column=0, padx=(18, 60), pady=12)

        tk.Label(
            frame_saldo,
            text="Saldo disponible",
            font=("Arial", 10),
            bg="white",
            fg="#1A2A44"
        ).pack(anchor="w")

        self.lbl_saldo = tk.Label(
            frame_saldo,
            text="$0.00",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#1A2A44"
        )
        self.lbl_saldo.pack(anchor="w")

        frame_importe = tk.Frame(frame_operar, bg="white")
        frame_importe.grid(row=0, column=1, padx=(0, 20), pady=12)

        tk.Label(
            frame_importe,
            text="Importe (MXN)",
            font=("Arial", 10),
            bg="white",
            fg="#1A2A44"
        ).pack(anchor="w")

        self.txt_importe = tk.Entry(
            frame_importe,
            width=24,
            font=("Arial", 12),
            relief="flat",
            highlightbackground="#C5CEDC",
            highlightcolor="#22529A",
            highlightthickness=1
        )
        self.txt_importe.pack(pady=(4, 0), ipady=5)

        frame_botones = tk.Frame(frame_operar, bg="white")
        frame_botones.grid(row=0, column=2, pady=(30, 12))

        tk.Button(
            frame_botones,
            text="Depositar",
            font=("Arial", 10, "bold"),
            bg="#22529A",
            fg="white",
            activebackground="#22529A",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=6,
            command=self.depositar
        ).pack(side="left")

        borde_retirar = tk.Frame(frame_botones, bg="#C5CEDC", padx=1, pady=1)
        borde_retirar.pack(side="left", padx=(12, 0))

        tk.Button(
            borde_retirar,
            text="Retirar",
            font=("Arial", 10, "bold"),
            bg="#F5F7FB",
            fg="#1A2A44",
            activebackground="#F5F7FB",
            activeforeground="#1A2A44",
            relief="flat",
            bd=0,
            padx=14,
            pady=6,
            command=self.retirar
        ).pack()

        # -----------------------------
        # HISTORIAL - TREEVIEW
        # -----------------------------
        frame_historial = tk.Frame(
            self.ventana,
            bg="white",
            highlightbackground="#C5CEDC",
            highlightthickness=1
        )
        frame_historial.pack(fill="both", expand=True, padx=25)

        tk.Label(
            frame_historial,
            text="Historial de movimientos",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#1A2A44"
        ).pack(anchor="w", padx=18, pady=(12, 8))

        self.tabla = ttk.Treeview(
            frame_historial,
            columns=("fecha", "operacion", "importe", "saldo"),
            show="headings",
            height=4
        )

        self.tabla.heading("fecha", text="Fecha y hora", anchor="w")
        self.tabla.heading("operacion", text="Operación", anchor="w")
        self.tabla.heading("importe", text="Importe (MXN)", anchor="w")
        self.tabla.heading("saldo", text="Saldo (MXN)", anchor="w")

        self.tabla.column("fecha", width=220, anchor="w")
        self.tabla.column("operacion", width=200, anchor="w")
        self.tabla.column("importe", width=200, anchor="w")
        self.tabla.column("saldo", width=200, anchor="w")

        self.tabla.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        # -----------------------------
        # MENSAJE DE ESTADO
        # -----------------------------
        self.lbl_estado = tk.Label(
            self.ventana,
            text="",
            font=("Arial", 10),
            bg="#F5F7FB",
            fg="#2D6A4F",
            anchor="w"
        )
        self.lbl_estado.pack(fill="x", padx=28, pady=(8, 12))

        self.ventana.protocol("WM_DELETE_WINDOW", self.salir)

    # =====================================================
    # MENSAJES
    # =====================================================
    def mostrar_estado(self, texto, correcto=True):

        if correcto:
            color = "#2D6A4F"
        else:
            color = "#B3261E"

        self.lbl_estado.config(text=texto, fg=color)

    def mostrar_error(self, texto):

        self.mostrar_estado(texto, False)
        messagebox.showwarning("Operación rechazada", texto)

    # =====================================================
    # MOSTRAR CUENTA
    # =====================================================
    def mostrar_cuenta(self, numero):

        # Eliminar datos actuales de la tabla
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        if numero is None:
            self.numero_actual = None
            self.lbl_titular.config(text="Titular: ")
            self.lbl_saldo.config(text="$0.00")
            return

        cuenta = self.banco.buscar_cuenta(numero)

        self.numero_actual = cuenta[0]
        self.lbl_titular.config(text="Titular: " + cuenta[1])
        self.lbl_saldo.config(text="$" + format(cuenta[2], ",.2f"))

        # Mostrar los movimientos
        for mov in self.banco.historial(cuenta[0]):

            self.tabla.insert(
                "",
                tk.END,
                values=(
                    mov[0],
                    mov[1],
                    "$" + format(mov[2], ",.2f"),
                    "$" + format(mov[3], ",.2f")
                )
            )

        # Bajar hasta el ultimo movimiento
        filas = self.tabla.get_children()

        if filas:
            self.tabla.see(filas[-1])

    # =====================================================
    # CREAR CUENTA
    # =====================================================
    def crear_cuenta(self):

        try:
            cuenta = self.banco.abrir_cuenta(self.txt_titular.get())

        except ErrorBanco as error:
            self.mostrar_error(str(error))
            return

        self.txt_titular.delete(0, tk.END)
        self.txt_numero.delete(0, tk.END)
        self.txt_numero.insert(0, cuenta[0])

        self.mostrar_cuenta(cuenta[0])

        self.mostrar_estado(
            "Cuenta " + cuenta[0] + " creada correctamente."
        )

        messagebox.showinfo(
            "Cuenta creada",
            "Número de cuenta: " + cuenta[0] + "\n"
            "Titular: " + cuenta[1] + "\n"
            "Saldo inicial: $0.00"
        )

    # =====================================================
    # BUSCAR CUENTA
    # =====================================================
    def buscar(self):

        try:
            cuenta = self.banco.buscar_cuenta(self.txt_numero.get())

        except ErrorBanco as error:
            self.mostrar_cuenta(None)
            self.mostrar_error(str(error))
            return

        self.txt_numero.delete(0, tk.END)
        self.txt_numero.insert(0, cuenta[0])

        self.mostrar_cuenta(cuenta[0])
        self.mostrar_estado("Cuenta " + cuenta[0] + " encontrada.")

    # =====================================================
    # DEPOSITAR
    # =====================================================
    def depositar(self):

        # Comprobar que haya una cuenta
        if self.numero_actual is None:
            self.mostrar_error("Primero busque o cree una cuenta.")
            return

        try:
            self.banco.depositar(self.numero_actual, self.txt_importe.get())

        except ErrorBanco as error:
            self.mostrar_error(str(error))
            return

        self.txt_importe.delete(0, tk.END)
        self.mostrar_cuenta(self.numero_actual)
        self.mostrar_estado(
            "Última operación: depósito registrado correctamente."
        )

    # =====================================================
    # RETIRAR
    # =====================================================
    def retirar(self):

        # Comprobar que haya una cuenta
        if self.numero_actual is None:
            self.mostrar_error("Primero busque o cree una cuenta.")
            return

        try:
            self.banco.retirar(self.numero_actual, self.txt_importe.get())

        except ErrorBanco as error:
            self.mostrar_error(str(error))
            return

        self.txt_importe.delete(0, tk.END)
        self.mostrar_cuenta(self.numero_actual)
        self.mostrar_estado(
            "Última operación: retiro registrado correctamente."
        )

    # =====================================================
    # SALIR
    # =====================================================
    def salir(self):
        self.banco.base_datos.cerrar()
        self.ventana.destroy()


# PROGRAMA PRINCIPAL
base_datos = BaseDatos()
banco = Banco(base_datos)

ventana = tk.Tk()
aplicacion = BancoApp(ventana, banco)
ventana.mainloop()