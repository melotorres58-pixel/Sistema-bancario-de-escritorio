# Sistema Bancario de Escritorio

**Alumna:** Melody Silviana Torres Ahedo

Aplicación de escritorio desarrollada en **Python** con **Tkinter** y **SQLite** para la gestión integral de cuentas bancarias, depósitos, retiros y consulta cronológica de historial de movimientos con persistencia transaccional.

---

## Requisitos del Sistema

* **Sistema operativo:** Windows, macOS o Linux.
* **Python:** Versión **3.10 o superior**.
* **Dependencias:** Ninguna librería externa. El sistema funciona únicamente con módulos de la biblioteca estándar de Python (`tkinter`, `sqlite3`, `re` y `datetime`).

---

## Instalación y Ejecución desde Cero

1. **Descargar o clonar el repositorio:**
   ```bash
   git clone https://github.com/TU-USUARIO/sistema-bancario-tkinter.git
   cd sistema-bancario-tkinter
   ```

2. **Ejecutar la aplicación (elige una opción):**
   * **Desde Terminal / Consola:**
     ```bash
     python sistema_bancario.py
     ```
   * **Desde PyCharm:**
     1. Abre PyCharm, selecciona **Open** y elige la carpeta del proyecto.
     2. Verifica que haya un intérprete de Python 3.10+ activo en la esquina inferior derecha.
     3. Abre `sistema_bancario.py` y presiona el botón verde **Run** ($\blacktriangleright$).

3. **Inicialización automática de la base de datos:**
   * Al iniciar por primera vez, el sistema crea automáticamente el archivo `banco.db` en la raíz del proyecto con las tablas `cuentas` y `movimientos` e integridad referencial activa (`PRAGMA foreign_keys = ON`).
   * La definición SQL detallada también puede revisarse en [schema_2.sql](schema_2.sql).

---

## Arquitectura del Proyecto (POO)

El código fuente ([sistema_bancario.py](sistema_bancario.py)) está estructurado en tres capas independientes y una excepción personalizada:

* **`BaseDatos`:** Administra la conexión SQLite, crea las tablas, utiliza sentencias parametrizadas (`?`) contra inyección SQL y asegura atomicidad mediante `commit()` y `rollback()`.
* **`Banco`:** Implementa las reglas de negocio, valida nombres completos (mínimo dos palabras y solo letras), valida importes positivos con máximo dos decimales y bloquea retiros sin saldo suficiente.
* **`BancoApp`:** Construye la interfaz gráfica en Tkinter, captura los eventos del usuario y actualiza en tiempo real el saldo disponible, los mensajes de estado y la tabla de historial (`Treeview`).
* **`ErrorBanco`:** Excepción personalizada que comunica errores controlados hacia la interfaz sin interrumpir la ejecución del programa.

---

## Contenido del Repositorio

* [sistema_bancario.py](sistema_bancario.py) — Código fuente principal de la aplicación.
* [schema_2.sql](schema_2.sql) — Script SQL comentado con la estructura de tablas y llaves foráneas.
* [manual y guia.md](manual%20y%20guia.md) — Guía detallada de instalación (Consola y PyCharm) y manual de usuario paso a paso.
* [Evidencia de Pruebas.pdf](Evidencia%20de%20Pruebas.pdf) — Documentación con capturas de pantalla de los 6 casos de prueba mínimos ejecutados.