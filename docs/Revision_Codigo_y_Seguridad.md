# Revisión de Código, Seguridad y Verificaciones — Módulo 3 (Grupo 3)

**Integrantes:** Mónica Elvira González Zeballos y Julio César González Benítez (**Grupo N.º 3**)  
**Repositorio:** `https://github.com/cegonza/grupo3-gestor-incidencias-isa`  
**Rama revisada:** `feature/priority` → `main` | **Etiqueta:** `m3`

---

## 1. Resumen del Cambio Revisado (`HU-03 · Prioridad`)
* **Problema / Necesidad:** La versión base (`v1`) registraba incidencias únicamente con `id`, `title` y `status`, impidiendo distinguir urgencias o filtrar la cola de atención.
* **Solución implementada:** Mejora vertical completa en 4 capas: migración versionada `v1 → v2` en `db.py` (`priority` con `DEFAULT 'normal'` y `CHECK`), contrato REST tipado y filtro opcional en `main.py` / `service.py`, interfaz web segura en `static/index.html` y suite automatizada `T01–T09` en `tests/test_api.py`.
* **Cómo probarlo:** Ejecutar `python -m pytest -v` (15 pruebas automatizadas con BD temporal) o desplegar con Docker (`docker build` + `docker run` con volumen `tickets-data`) y verificar `/` y `/docs`.

---

## 2. Checklist de Revisión de Código y Seguridad (9 Controles Verificados)

| # | Dimensión | Control Revisado | Estado | Evidencia Verificada |
| :-: | :--- | :--- | :---: | :--- |
| **1** | **Funcionalidad (`CA1`, `CA3`, `CA6`)** | Alta con `priority` (`high`/`normal`/`low`), default `normal`, actualización `PUT`, filtro `?priority=`, selector/filtro independiente y estado vacío `"No hay incidencias"`. | **Aprobado** | `tests/test_api.py` (`T01`, `T03`, `T07`, `T08`), `docs/evidencias/ui_*.png` y `docs/evidencias/api_y_seguridad_log.txt`. |
| **2** | **Integridad de Datos (`CA2`)** | Migración `v1 → v2` dentro de `BEGIN IMMEDIATE` en `db.py`; conserva `id` y `title` previos asignando `normal` y registra versión `2` una sola vez en reinicios sucesivos. | **Aprobado** | Commit `b440363`, `test_t04_migration_v1_to_v2_preserves_data_and_is_idempotent` y `docs/evidencias/migracion_v1_v2_log.txt`. |
| **3** | **Validación en Servidor (`CA4`)** | `TicketIn` restringe `priority: Literal["low","normal","high"]`, `title` (3–120 car.) y `ConfigDict(extra="forbid")`; `GET /tickets` valida el parámetro `priority` devolviendo `422` ante `"urgente"`. | **Aprobado** | `main.py` líneas 25–35 y 65–70; `test_validation` y `test_t02_invalid_priority_rejected_422`. |
| **4** | **Control de Acceso (`CA5` / `T09`)** | Separación de roles en servidor (`role()` / `admin()`) con `hmac.compare_digest`: `401` sin token o token inválido, `403` para `reader` al escribir **verificando lista idéntica antes y después**. | **Aprobado** | `main.py` líneas 37–49; `test_t05_reader_cannot_write_and_list_unchanged` y `test_t09_access_without_token_returns_401`. |
| **5** | **Prevención de Inyección SQL** | Todas las consultas (`INSERT`, `SELECT`, `WHERE priority=?`, `UPDATE`, `DELETE`) utilizan marcadores `?` con tuplas separadas; cero concatenación de entradas de usuario en SQL. | **Aprobado** | `service.py` líneas 9–55; `test_text_literal` (`"O'Reilly; test"`). |
| **6** | **Seguridad Frontend (XSS y Errores HTTP)** | Renderizado del listado y badges estrictamente con `textContent` (cero `innerHTML`); `fetch` valida `if (!res.ok) throw new Error(...)` mostrando `HTTP 401`/`403`/`422` sin ocultarlos; filtro armado con `URLSearchParams`. | **Aprobado** | `static/index.html`; `test_t08_frontend_contains_priority_controls_and_safe_dom` y `docs/evidencias/ui_reader_error_403.png`. |
| **7** | **Regresión de Comportamiento Previo** | Cierre de incidencia sigue siendo atómico (`200` primer cierre, `409` segundo cierre), `404` en ID inexistente, CRUD completo y `/health` intactos. | **Aprobado** | Las 6 pruebas base preservadas + `test_t06_close_twice_returns_200_then_409` (`15/15 passed`). |
| **8** | **Protección de Secretos e Higiene Git** | `.gitignore` excluye `.venv/`, `*.db`, `.env`, `__pycache__/`, `.pytest_cache/`; `git archive` sin archivos prohibidos; logs y capturas sanitizados sin tokens ni contraseñas; campo token con `type="password"` y `autocomplete="off"`. | **Aprobado** | Auditoría de `.zip` (`FORBIDDEN_FILES_COUNT: 0`, `SECRET_HITS: 0`) y `docs/Plantilla_Defecto_o_Riesgo.md` (`RISK-01`). |
| **9** | **Reproducibilidad y DevOps** | `README.md` documentado para Windows PowerShell, Linux/macOS y Docker; verificación en `Python 3.13.7` (Windows), `Python 3.12.16` (Linux Docker) y contenedor `gestor-incidencias` con usuario no-root (`appuser`) y volumen persistente `tickets-data`. | **Aprobado** | `docs/evidencias/pytest_output.txt`, `docs/evidencias/docker_y_linux_log.txt` y `.github/workflows/ci.yml`. |

---

## 3. Revisión de Arquitectura y Principios Aplicados
* **Responsabilidad Única (SRP):** `main.py` concentra HTTP, Pydantic y permisos; `service.py` las reglas y consultas SQL parametrizadas; `db.py` la conexión transaccional y migraciones; `static/index.html` únicamente presentación.
* **Reglas sin duplicación:** La validación definitiva de `priority` y la transición `open → closed` viven en el servidor y en la base de datos (`CHECK`), nunca delegadas solo al navegador.
* **Riesgo residual documentado con transparencia:** Ver `RISK-01` en [`docs/Plantilla_Defecto_o_Riesgo.md`](Plantilla_Defecto_o_Riesgo.md) respecto a tokens compartidos didácticos frente a evolución multiusuario en el Módulo 4.

## 4. Aprobación de Revisión (Grupo N.º 3)
* **Implementación Frontend / Validación UI `T08` / Matriz / Documentación:** Mónica Elvira González Zeballos
* **Implementación Backend / Migración / Pruebas / DevOps:** Julio César González Benítez
* **Resultado de revisión cruzada:** **Aprobado para integración en `main` y etiqueta `m3`** (sin defectos abiertos; `RISK-01` aceptado y mitigado para M3).
