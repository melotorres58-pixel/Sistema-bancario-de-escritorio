# Sistema Bancario de Escritorio

**Alumna:** Melody Silviana Torres Ahedo

## Parte 1: Guía de Instalación y Ejecución desde Cero

Esta sección explica cómo preparar el entorno y ejecutar la aplicación en cualquier computadora desde cero, ya sea mediante consola o utilizando un entorno de desarrollo como PyCharm.

### 1. Requisitos del sistema

* **Sistema operativo:** Windows, macOS o Linux.

* **Python:** Versión **3.10 o superior**.

* **Librerías necesarias:** Ninguna externa. El proyecto funciona únicamente con las librerías incluidas por defecto en Python (`tkinter`, `sqlite3`, `re` y `datetime`).

### 2. Instalación de Python (si no está instalado)

1. Descarga el instalador oficial desde [python.org](https://www.python.org/downloads/).

2. Ejecuta el instalador y **marca la casilla "Add Python to PATH"** antes de hacer clic en *Install Now*.

3. Verifica la instalación abriendo una terminal (CMD o PowerShell en Windows) y ejecutando:

   ```
   python --version
   
   ```

### 3. Descarga y preparación del proyecto

1. Descarga los archivos del repositorio (o clónalo si usas Git):

   ```
   git clone https://github.com/TU-USUARIO/sistema-bancario-tkinter.git
   
   ```

2. Entra a la carpeta del proyecto donde se encuentra el archivo principal (`sistema_bancario.py`).

### 4. Ejecución de la aplicación

Puedes ejecutar el sistema mediante **dos métodos**:

#### Opción A: Ejecución desde Terminal / Consola

1. Abre una terminal dentro de la carpeta del proyecto.

2. Ejecuta el siguiente comando:

   ```
   python sistema_bancario.py
   
   ```

#### Opción B: Ejecución desde PyCharm

1. Abre **PyCharm** (Community o Professional Edition).

2. En la pantalla de inicio, haz clic en **Open** (Abrir) y selecciona la carpeta donde guardaste el proyecto.

3. Verifica que PyCharm tenga configurado un intérprete de Python válido (en la esquina inferior derecha debe aparecer la versión de Python instalada, por ejemplo `Python 3.10` o superior; si no aparece, haz clic ahí y selecciona *Add New Interpreter* $\rightarrow$ *Add Local Interpreter*).

4. En el panel izquierdo (*Project*), haz doble clic sobre el archivo `sistema_bancario.py` para abrirlo en el editor.

5. Para ejecutar el programa, haz clic en el botón verde **Run** ($\blacktriangleright$) en la barra superior, o haz clic derecho dentro del código y selecciona **Run 'sistema_bancario'**.

### 5. Inicialización automática de la base de datos

* Al abrirse por primera vez (desde consola o desde PyCharm), el sistema crea automáticamente el archivo `banco.db` en la misma carpeta del proyecto con las tablas `cuentas` y `movimientos` listas para usarse. No es necesario configurar ningún servidor de base de datos adicional.

## Parte 2: Manual de Usuario

Este manual describe cómo utilizar cada apartado de la ventana **Operaciones bancarias**.

### 1. Abrir una cuenta nueva

1. Ubica el recuadro **Abrir cuenta** en la parte superior izquierda.

2. En el campo **Nombre del titular**, escribe el nombre completo del cliente (nombre y apellido, únicamente letras, por ejemplo: *Ana López*).

3. Haz clic en el botón azul **Crear cuenta**.

4. **Resultado:** El sistema genera un número de cuenta único de 4 dígitos (por ejemplo, `0001`), inicializa el saldo en **\$0.00**, muestra una ventana de confirmación y carga la cuenta automáticamente en pantalla.

### 2. Consultar una cuenta existente

1. Ubica el recuadro **Consultar cuenta** en la parte superior derecha.

2. En el campo **Número de cuenta**, escribe el número asignado (puedes escribir `0001` o simplemente `1`).

3. Haz clic en el botón **Buscar**.

4. **Resultado:** Si la cuenta existe, se mostrará el nombre del titular, su saldo disponible actual y su historial de movimientos. Si no existe, aparecerá una advertencia indicando que la cuenta no fue encontrada.

### 3. Realizar un depósito

1. Asegúrate de tener una cuenta activa en pantalla (ya sea recién creada o buscada).

2. En la sección intermedia, ubica el campo **Importe (MXN)** y escribe la cantidad a depositar (debe ser un número positivo con máximo dos decimales, por ejemplo: `1000` o `1000.00`).

3. Haz clic en el botón azul **Depositar**.

4. **Resultado:** El **Saldo disponible** se actualiza sumando el importe, se agrega una fila en el **Historial de movimientos** con la fecha, hora, tipo de operación (*Depósito*), importe y nuevo saldo, y se actualiza el mensaje inferior.

### 4. Realizar un retiro

1. Con una cuenta activa en pantalla, escribe la cantidad a retirar en el campo **Importe (MXN)**.

2. Haz clic en el botón **Retirar**.

3. **Resultado:**

   * Si el importe es menor o igual al **Saldo disponible**, se descuenta el monto, se registra el movimiento como *Retiro* en el historial y el saldo se actualiza (si retiras el total disponible, el saldo queda en **\$0.00**).

   * Si el importe supera el saldo disponible o tiene un formato inválido (negativo, letras, cero o más de dos decimales), la operación es rechazada con un mensaje de alerta y tanto el saldo como el historial permanecen intactos.

### 5. Consultar el historial de movimientos y persistencia

* En el recuadro inferior **Historial de movimientos** se muestran en orden cronológico todas las operaciones válidas realizadas en la cuenta seleccionada: **Fecha y hora**, **Operación**, **Importe (MXN)** y **Saldo (MXN)**.

* Toda la información queda guardada en el archivo `banco.db`. Si cierras la aplicación y la vuelves a abrir, solo debes buscar nuevamente el número de cuenta para recuperar su saldo y todos sus movimientos previos.