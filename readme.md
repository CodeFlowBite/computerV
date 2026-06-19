# Sistema de Asistencia Automatizada con Reconocimiento Facial

Sistema de control de asistencia en tiempo real basado en reconocimiento facial. Detecta rostros desde la webcam, identifica si la persona está autorizada en la base de datos y registra su asistencia en un historial. Si detecta a alguien **no registrado**, lo marca como intruso/desconocido, guarda su fotografía y lo añade al historial como evento no autorizado.

## Características

- Detección de rostros en tiempo real con OpenCV (Haar Cascade).
- Reconocimiento facial con [DeepFace](https://github.com/serengil/deepface) (modelo Facenet).
- Procesamiento de reconocimiento en un hilo separado, para no bloquear el video.
- Registro automático de asistencia para personas autorizadas (una vez por día).
- Detección y registro de personas desconocidas, con captura de su foto en `desconocidos/`.
- Persistencia en SQLite (usuarios, historial de asistencia).
- Scripts auxiliares para administrar usuarios y limpiar el historial.

## Arquitectura

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Loop principal: captura de video, detección de rostros, orquestación del hilo de reconocimiento y actualización de UI. |
| `detector.py` | Detección de rostros en el frame usando Haar Cascade. |
| `recognition.py` | Reconocimiento facial con DeepFace contra la carpeta `database/`. Incluye un cooldown interno (`time_limt`) para no ejecutar el modelo en cada frame. |
| `register.py` | Lógica de registro: agrega personas autorizadas o desconocidas al historial (`historial.db`), evita duplicados el mismo día. |
| `check.py` | Verifica si una persona reconocida existe en la base de datos de usuarios (`usuarios.db`). |
| `database.py` | Clase `Database`: wrapper genérico sobre SQLite (crear tablas, insertar, consultar, eliminar registros). |
| `modificar_users.py` | Script manual para administrar la tabla de usuarios autorizados (alta/baja). |
| `clear_history.py` | Script manual para vaciar el historial de asistencia. |
| `get_history.py` | Script manual para consultar e imprimir en consola todos los registros del historial de asistencia. |

### Flujo general

1. `main.py` captura frames de la cámara y detecta rostros con `detector.py`.
2. Por cada rostro detectado, si no hay un reconocimiento en curso, se guarda la imagen (`temp.jpg`) y se lanza un hilo que ejecuta `reconocimiento_facial()`.
3. `recognition.py` compara la imagen contra `database/` con DeepFace y devuelve un nombre (o `"Desconocido"`) — respetando un cooldown interno para no saturar el reconocimiento.
4. Cuando el hilo obtiene un resultado real, `main.py` llama a `actualizar_historial()`:
   - Si la persona es conocida → `check.py` valida que esté en `usuarios.db` → `register.py` la agrega al historial (si no se registró ya ese día).
   - Si es desconocida → `register.py` la agrega al historial como `"no autorizado"` y guarda su foto en `desconocidos/`.

## Requisitos

- Entorno virtual
- Python 3.9+
- Webcam
- Dependencias principales:
  - `opencv-python`
  - `deepface`

Las librerias se pueden instalar automaticamente mediante el archivo requiremets.txt:

```bash
pip install -r requirements.txt
```

## Estructura de carpetas

```
proyecto/
├── main.py
├── detector.py
├── recognition.py
├── register.py
├── check.py
├── database.py
├── modificar_users.py
├── clear_history.py
├── get_history.py
├── modelos/
│   └── haarcascade_frontalface_default.xml
├── database/              # fotos de personas autorizadas (una carpeta por persona)
│   ├── Alan/
│   │   └── foto1.jpg
│   └── ...
├── desconocidos/          # fotos capturadas de personas no reconocidas
├── usuarios.db
├── historial.db
└── README.md
```

> ⚠️ El nombre de cada carpeta dentro de `database/` debe coincidir **exactamente** con el `nombre` registrado en `usuarios.db`, ya que así se identifica a la persona.

## Instalación del proyecto

```bash
git clone <url-del-repo>
cd <proyecto>
pip install opencv-python deepface
```

Asegúrate de tener `modelos/haarcascade_frontalface_default.xml` (puedes descargarlo del repo oficial de OpenCV) y crear la carpeta `database/` con subcarpetas por persona, cada una con al menos cinco fotos de referencia.

## Uso

### 1. Agregar fotos de la persona en `database/`

Antes de registrar a alguien como usuario autorizado, necesitas darle al sistema fotos de referencia para que DeepFace pueda reconocerlo.

1. Dentro de la carpeta `database/`, crea una nueva carpeta con el **nombre exacto** de la persona (este nombre es el que se usará en todo el sistema, así que cuida mayúsculas/espacios).

   ```
   database/
   └── Alan/
   ```

2. Agrega dentro de esa carpeta una o varias fotos del rostro de la persona (`.jpg` o `.png`). Mientras más fotos con buena iluminación y ángulos distintos, mejor será el reconocimiento.

   ```
   database/
   └── Alan/
       ├── foto1.jpg
       ├── foto2.jpg
       └── foto3.jpg
   ```

3. Repite el proceso por cada persona que quieras autorizar:

   ```
   database/
   ├── Alan/
   │   ├── foto1.jpg
   │   └── foto2.jpg
   └── Maria/
       ├── foto1.jpg
       └── foto2.jpg
   ```

> ⚠️ El nombre de la carpeta (`Alan`, `Maria`, etc.) es justamente lo que DeepFace devuelve al reconocer a la persona, y es el mismo nombre que debes usar al registrarla en la base de datos de usuarios (paso 2). Si no coinciden exactamente, el sistema la tratará como una persona no registrada aunque su rostro sí sea reconocido.

> 💡 La primera vez que ejecutes el reconocimiento después de agregar fotos nuevas, DeepFace puede tardar un poco más, ya que genera un archivo de representaciones (`.pkl`) dentro de `database/` para acelerar búsquedas futuras. Si agregas o quitas fotos más adelante, borra ese archivo `.pkl` para que se regenere con los cambios.

### 2. Registrar usuarios autorizados

Edita `modificar_users.py` para agregar a las personas autorizadas (el nombre debe coincidir con su carpeta en `database/`):

```python
db.agregar_registro({"nombre": "Alan", "status": "autorizado"}, "usuarios")
```

Y ejecútalo:

```bash
python modificar_users.py
```

### 3. Ejecutar el sistema de asistencia

```bash
python main.py
```

- Se abrirá la ventana de cámara con el rectángulo y nombre de la persona detectada.
- Si el rostro coincide con alguien en `database/` y está autorizado en `usuarios.db`, se registra su asistencia.
- Si el rostro no coincide con nadie, se marca como "Desconocido", se guarda su foto en `desconocidos/` y se registra como evento no autorizado.
- Presiona `q` para salir.

### 4. Consultar el historial

Para ver en consola todos los registros de asistencia (autorizados y desconocidos):

```bash
python get_history.py
```

### 5. Limpiar el historial (opcional)

```bash
python clear_history.py
```

## Configuración

| Parámetro | Archivo | Descripción |
|---|---|---|
| `time_limt` | `recognition.py` | Tiempo mínimo (segundos) entre cada ejecución del modelo de reconocimiento. |
| `umbral` | `recognition.py` | Distancia máxima de DeepFace para considerar un rostro como reconocido (menor = más estricto). |
| `model_name` | `recognition.py` | Modelo de DeepFace usado (`Facenet` por defecto). |

## Notas y limitaciones

- El reconocimiento corre en un hilo aparte; el nombre mostrado puede tardar unos segundos en actualizarse mientras se procesa.
- Cada persona autorizada solo se registra **una vez por día** en el historial (ver `register.py`).
- Las personas desconocidas se registran en **cada ciclo de reconocimiento** (no hay deduplicación), por lo que pueden generarse múltiples registros y fotos si la persona permanece frente a la cámara.
- El reconocimiento depende de la calidad/cantidad de fotos de referencia en `database/`.