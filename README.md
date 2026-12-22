# Gestor de Incidencias — Mesa de Ayuda (Proyecto Final Integrador M4 · Grupo 3)

**FP-UNA · UNP — Diplomado en Ingeniería de Software Aplicada (Módulo 4)**  
**Integrantes (Grupo N.º 3):** Julio César González Benítes y Mónica Elvira González Zeballos  
**Repositorio M4:** `https://github.com/cegonza/m4-proyecto-final-grupo3` *(hereda el historial base de M3 preservando intacto el repositorio anterior `grupo3-gestor-incidencias-isa`)*

---

## 1. Problema, Usuarios y Alcance
Las mesas de ayuda pequeñas suelen registrar incidencias en planillas o mensajes dispersos, perdiendo visibilidad de qué casos son urgentes, cuáles siguen abiertos y cómo se resolvieron. Esta aplicación web centraliza el ciclo de vida de incidencias con persistencia en SQLite, validación estricta en servidor, control de acceso por roles y despliegue reproducible.

* **Usuarios:**
  * **Administrador (`ADMIN_TOKEN`):** Crea incidencias, asigna/actualiza prioridad, filtra, cierra incidencias con nota de resolución y elimina registros.
  * **Lector (`READER_TOKEN`):** Consulta el listado, aplica filtros combinados y visualiza el panel de métricas; toda operación de escritura es rechazada con `HTTP 403`.
* **Fuera de alcance (limitaciones declaradas):** Autenticación individual con gestión de usuarios/JWT (`RISK-01`), adjuntos binarios, notificaciones por correo y despliegue público en Internet.

---

## 2. Historias de Usuario Funcionales (`HU-01` a `HU-04`)

| ID | Historia (Rol, Acción, Beneficio) | Criterios Observables Principales | Estado |
| :---: | :--- | :--- | :---: |
| **`HU-01`** | Como administrador, quiero registrar incidencias con título válido para llevar seguimiento ordenado. | Título 3–120 car. (`201`, `status=open`); inválido o campo extra → `422`; lector → `403`; sin token → `401`. | Completo |
| **`HU-02`** | Como administrador, quiero cerrar incidencias resueltas para distinguir pendientes de finalizadas. | `PATCH /tickets/{id}/close` cambia `open → closed` (`200`); segundo cierre → `409`; inexistente → `404`. | Completo |
| **`HU-03`** *(M3)* | Como administrador, quiero clasificar incidencias por prioridad (`low`, `normal`, `high`) y filtrarlas para priorizar urgencias. | Migración `v2` conserva datos `v1` con `normal`; `GET /tickets?priority=high` parametrizado; `urgente` → `422`. | Completo |
| **`HU-04`** *(M4)* | Como operador/administrador, quiero documentar la nota de resolución al cerrar, filtrar por estado/prioridad/título y ver métricas para auditar y ubicar casos rápidamente. | Migración `v3` (`resolution_note`, `closed_at` UTC); nota opcional 5–240 car. (`422` si inválida); `GET /tickets?priority=&status=&q=` parametrizado y escapado; `GET /tickets/stats` (`200`). | Completo |

---

## 3. Autoría y Aportes Verificables (Grupo N.º 3)
* **Código base reutilizado (cátedra FP-UNA · UNP, commit `8526b58`):** Estructura base FastAPI/SQLite/HTML/JS `v1` (`HU-01`, `HU-02`, 6 pruebas iniciales, plantillas CI y `Dockerfile`).
* **Julio César González Benítes:** Migraciones versionadas `v2` (`b440363`) y `v3` (`2560cce`) en `db.py`, endpoints y servicios parametrizados `HU-03` (`e8ab0b6`) y `HU-04` (`0ab7f3a`), suite automatizada `pytest` (`T01–T16`, 22 pruebas en `c83cd54`), diagramas de arquitectura/datos y despliegue Docker en Ubuntu Linux (`Python 3.12`).
* **Mónica Elvira González Zeballos:** Interfaz web segura `static/index.html` con `textContent`, selector, filtros combinados, tarjetas de métricas y nota de resolución (`a267deb`, `4f84929`), validación funcional UI (`T08`), `Matriz_Pruebas_M4.csv`, revisión de código/seguridad, `RISK-01`, informe técnico y presentación de defensa.

---

## 4. Instalación, Configuración y Ejecución Reproducible

Requisitos: Python `3.12+` (verificado en **Windows `Python 3.13.7`** y **Linux Docker `Python 3.12.16`**).

### 4.1 Instalación local
```powershell
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```
```bash
# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

### 4.2 Variables de entorno y arranque (usar tokens propios locales; nunca publicar secretos)
```powershell
# Windows PowerShell
$env:ADMIN_TOKEN="<tu-token-admin-local>"
$env:READER_TOKEN="<tu-token-reader-local>"
python -m uvicorn main:app --reload
```
```bash
# Linux / macOS
export ADMIN_TOKEN=<tu-token-admin-local>
export READER_TOKEN=<tu-token-reader-local>
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```
Abrir `http://127.0.0.1:8000` (interfaz web) y `http://127.0.0.1:8000/docs` (Swagger UI).

### 4.3 Ejecución de pruebas automatizadas (22 pruebas)
```bash
python -m pytest -v
```
Las pruebas usan SQLite temporal aislado (`tmp_path`). Resultado verificado: **`22 passed`** (Windows `2,43 s` y Linux `python:3.12-slim` `1,23 s`).

### 4.4 Ejecución con Docker (opcional, verificada en Ubuntu Server)
```bash
docker build -t gestor-incidencias-m4 .
docker volume create tickets-data-m4
docker run --rm -p 127.0.0.1:8001:8000 -e ADMIN_TOKEN -e READER_TOKEN -v tickets-data-m4:/data gestor-incidencias-m4
```

---

## 5. Entregables del Proyecto Final M4 (`docs/m4/`)
* [`docs/m4/M4_Informe_Final_Grupo3.pdf`](docs/m4/M4_Informe_Final_Grupo3.pdf) y [`.docx`](docs/m4/M4_Informe_Final_Grupo3.docx) — Informe técnico integrador (4–5 páginas con diagramas embebidos).
* [`docs/m4/M4_Defensa_Grupo3.pdf`](docs/m4/M4_Defensa_Grupo3.pdf) y [`.pptx`](docs/m4/M4_Defensa_Grupo3.pptx) — Presentación oficial de 7 diapositivas para la defensa.
* [`docs/m4/Guion_Defensa_M4.md`](docs/m4/Guion_Defensa_M4.md) — Guion cronometrado de 5 minutos para ambos integrantes.
* [`docs/m4/Matriz_Pruebas_M4.csv`](docs/m4/Matriz_Pruebas_M4.csv) — Matriz completa `T01–T16` (16/16 `Pasa`).
* [`docs/m4/arquitectura_capas_m4.png`](docs/m4/arquitectura_capas_m4.png) y [`docs/m4/modelo_datos_er_m4.png`](docs/m4/modelo_datos_er_m4.png) — Diagramas de arquitectura y datos/migraciones.
* [`docs/m4/evidencias/`](docs/m4/evidencias/) — Logs sanitizados (`pytest_m4_output.txt`, `verificacion_m4_vivo_log.txt`) y capturas UI M4 sin tokens.
* [`docs/Plantilla_Defecto_o_Riesgo.md`](docs/Plantilla_Defecto_o_Riesgo.md) y [`docs/Revision_Codigo_y_Seguridad.md`](docs/Revision_Codigo_y_Seguridad.md) — Análisis de riesgo (`RISK-01`) y checklist de seguridad heredado y ampliado.
