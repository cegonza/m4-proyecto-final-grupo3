# Guion Cronometrado de Defensa (5 Minutos) — Proyecto Final M4 (Grupo N.º 3)

**Integrantes:** Julio César González Benítes y Mónica Elvira González Zeballos (Grupo N.º 3)  
**Presentación:** `docs/m4/M4_Defensa_Grupo3.pptx` / `.pdf` (7 diapositivas)  
**Recomendación clave:** Ocultar tokens reales en pantalla (`type="password"`), tener abierto `/` en el navegador, `/docs` (Swagger) y una terminal lista para correr `python -m pytest -v` si el docente lo solicita.

---

## Bloque 1 · Problema, usuarios y alcance (0:00 – 0:40 | 40 s — Mónica)
* **Diapositivas 1 y 2:** Presentar el proyecto **Gestor de Incidencias — Mesa de Ayuda** (`m4-proyecto-final-grupo3`), el problema que resuelve (centralizar reportes, priorizar urgencias y documentar cómo se cerró cada ticket) y sus dos usuarios: **Administrador** (gestiona el ciclo completo) y **Lector** (consulta, filtra y supervisa métricas).
* Delimitar qué queda fuera de alcance (autenticación multiusuario con JWT/LDAP y notificaciones por correo, proyectadas como mejoras futuras) y nombrar las 4 historias funcionales: `HU-01` (registrar), `HU-02` (cerrar con `200`/`409`), `HU-03` (prioridad y filtro de M3) y **`HU-04`** (cierre con nota de resolución + `closed_at` + filtros combinados y resumen en M4).

## Bloque 2 · Arquitectura y modelo de datos (0:40 – 1:35 | 55 s — Julio)
* **Diapositiva 3:** Explicar las 4 capas estrictamente separadas: `static/index.html` (presentación segura con `textContent`), `main.py` (FastAPI + Pydantic `extra="forbid"` + autorización Bearer `hmac.compare_digest`), `service.py` (regla atómica `UPDATE ... WHERE id=? AND status='open'` + SQL parametrizado `?` + escape de `LIKE`) y `db.py` (SQLite con migraciones idempotentes `v1 → v2 → v3` bajo `BEGIN IMMEDIATE`).
* Destacar por qué la migración versionada conserva los registros previos sin recrear la base de datos.

## Bloque 3 · Demostración en vivo (1:35 – 3:35 | 2 min — Mónica y Julio)
* **Diapositiva 4 → cambiar a navegador (`http://127.0.0.1:8000` o `http://<IP_PRIVADA_DOCKER>:8001`) y Swagger (`/docs`):**
  1. **Sin token (`401`):** Pulsar **Cargar** vacío → mostrar `HTTP 401` en rojo.
  2. **Como Admin (`HU-01` + `HU-03` + `HU-04`):** Ingresar token admin (enmascarado), mostrar tarjetas de resumen (`Total`, `Abiertas`, `Cerradas`, `Urgentes`), crear una incidencia `high` (ej. `"Caida enlace fibra"`), aplicar filtro combinado **`Prioridad: high` + `Estado: open` + búsqueda `"vpn"`** (`GET /tickets?priority=high&status=open&q=vpn`).
  3. **Regla de negocio y rechazo (`HU-02` + `HU-04`):** Ingresar una nota de resolución válida (`>= 5 car.`) y pulsar **Cerrar** → pasa a `closed` mostrando nota y `closed_at` UTC. En Swagger mostrar un rechazo real: **nota de 2 caracteres `"ok"` → `HTTP 422`** o **segundo cierre → `HTTP 409 Conflict`**.
  4. **Control de permisos (`CA5`):** Cambiar a token lector, consultar/filtrar (`200`) e intentar crear → **`HTTP 403`** sin alterar la lista.

## Bloque 4 · Calidad, seguridad y entrega DevOps (3:35 – 4:30 | 55 s — Julio)
* **Diapositivas 5 y 6:** Mostrar la salida real de **`python -m pytest -v` (22 passed)** en Windows (`Python 3.13.7`) y en Linux Docker (`Python 3.12.16` en `1,23 s`), la `Matriz_Pruebas_M4.csv` (`T01–T16` completos), el riesgo razonado `RISK-01`, `.gitignore` sin secretos ni `.db`, y el historial Git con commits atómicos desde `chore: baseline` → `tag m3` → `tag m4`.
* Aclarar honestamente que las verificaciones CI se ejecutaron localmente y en contenedor `python:3.12-slim` (declarado como verificación local reproducible, no CI remota).

## Bloque 5 · Conclusión, aportes y limitaciones (4:30 – 5:00 | 30 s — Mónica)
* **Diapositiva 7:** Resumir aportes concretos de cada integrante (Julio: migraciones `v2`/`v3`, API/servicio, suite `pytest` 22 pruebas y despliegue Docker; Mónica: interfaz web segura `textContent`, pruebas UI, matriz de pruebas, revisión de seguridad y documentación/presentación) y reconocer las limitaciones reales (tokens estáticos compartidos `RISK-01`, SQLite local, sin despliegue público).

---

## Preguntas frecuentes posibles del docente (respuestas rápidas)
* **¿Dónde se evita SQL injection en el buscador `q`?** En `service.py`: `_escape_like()` escapa `\`, `%` y `_` y pasa el valor en la tupla de parámetros con `LIKE ? ESCAPE '\'`, verificado en `test_t14_search_escapes_sql_wildcards_and_quotes`.
* **¿Por qué `GET /tickets/stats` está declarado antes de `GET /tickets/{ticket_id}` en `main.py`?** Porque FastAPI evalúa rutas en orden de registro; si `/{ticket_id}` estuviera antes, intentaría convertir `"stats"` a `int` devolviendo `422`.
* **¿Cómo se garantiza que no se pierdan datos al pasar de `v1 → v2 → v3`?** `db.py` abre una transacción `BEGIN IMMEDIATE`, consulta `schema_version` y aplica cada `ALTER TABLE` solo si esa versión no existe, verificado en `T04` y `T16`.
