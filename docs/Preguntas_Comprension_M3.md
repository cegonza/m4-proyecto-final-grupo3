# Respuestas a las Preguntas de Comprensión — Módulo 3 (Grupo 3)

**Integrantes:** Mónica Elvira González Zeballos y Julio César González Benítez (Grupo N.º 3)

---

## Laboratorio 1 · Desarrollo e Integración

### 1. ¿Por qué la validación de prioridad debe existir en el servidor? *(y dónde se valida)*
La prioridad se valida en el **servidor (`main.py` con Pydantic `Literal["low", "normal", "high"]` y `extra="forbid"`)** y se refuerza en la **base de datos (`db.py` con `CHECK(priority IN ('low','normal','high'))`)**. Debe existir en el servidor porque el navegador y los controles HTML (`<select>`) están bajo control del cliente y pueden eludirse fácilmente desde `curl`, Swagger, Postman o modificando el DOM. El servidor es la frontera confiable que protege el contrato REST y rechaza cualquier valor inválido (como `"urgente"`) con `HTTP 422` sin importar el cliente.

### 2. ¿Qué distingue una migración de recrear la base? *(y qué demuestra que no perdió datos)*
Recrear la base elimina el archivo o las tablas existentes destruyendo los registros previos. Una **migración versionada** (`v1 → v2` en `db.py`) aplica `ALTER TABLE` sobre la estructura existente dentro de una transacción explícita (`BEGIN IMMEDIATE`) y registra la versión `2` en `schema_version` para ejecutarse una única vez. Que no se perdieron datos se demuestra verificando que un ticket creado en `v1` conserva exactamente su **`id` y `title` originales** con `priority="normal"` tras migrar y reiniciar dos veces consecutivas (`T04` y `docs/evidencias/migracion_v1_v2_log.txt`).

### 3. ¿Por qué SQL parametrizado evita interpretar una entrada como instrucción?
Porque al usar marcadores de posición (`?`) y pasar los valores en una tupla separada (`conn.execute("SELECT * FROM tickets WHERE priority=?", (priority,))`), SQLite compila primero la estructura sintáctica fija de la sentencia SQL y vincula después los argumentos exclusivamente como **datos literales**. Así, textos con comillas simples o punto y coma (como `"O'Reilly; test"`) nunca alteran la sentencia ni permiten inyección SQL.

### 4. ¿Qué ocurre si la API devuelve 403 y la interfaz no verifica `res.ok`?
En JavaScript, `fetch()` solo rechaza la promesa por fallos de red, **no** por códigos HTTP de error (`401`, `403`, `409`, `422`). Si la interfaz omite `if (!res.ok) throw new Error(...)`, el flujo continúa como si la solicitud hubiese tenido éxito: intentará interpretar el JSON de error como un ticket válido o mostrará falsamente `"Operación correcta"` al usuario lector, ocultando que el servidor denegó la escritura. *(Por control de acceso `CA5`, cuando un lector intenta crear o modificar, el servidor responde `HTTP 403` sin cambiar ningún registro en la base y la interfaz despliega el error en rojo).*

---

## Laboratorio 2 · Calidad, Seguridad y DevOps

### 1. ¿Cuál es la diferencia entre verificación y validación?
* **Verificación** responde a *"¿estamos construyendo el producto correctamente?"*: comprueba que el software cumple las especificaciones técnicas y contratos definidos (por ejemplo, que `pytest` confirme códigos `201`/`422`/`403`/`409`, migración `v2` y consultas parametrizadas).
* **Validación** responde a *"¿estamos construyendo el producto correcto?"*: comprueba que la solución resuelve la necesidad real del usuario final en su contexto (por ejemplo, confirmar en la interfaz web que un administrador puede clasificar urgencias y filtrar rápidamente incidencias `high` para priorizar la mesa de ayuda).

### 2. ¿Por qué una prueba 403 debe comprobar también ausencia de efectos?
Porque recibir `HTTP 403 Forbidden` solo confirma el código de respuesta, no que la base haya permanecido intacta. Si existiera un error de orden en el código (persistir antes de autorizar o alterar parcialmente un registro antes de lanzar la excepción), la respuesta sería `403` pero con corrupción de datos. Por eso `test_t05_reader_cannot_write_and_list_unchanged` compara la lista completa **antes y después** del intento de escritura para demostrar ausencia total de efectos secundarios.

### 3. ¿Qué distingue una prueba de integración de una unitaria?
* Una **prueba unitaria** evalúa una función o componente aislado en memoria (usualmente con dobles o *mocks*), verificando lógica puntual con alta velocidad sin dependencias externas.
* Una **prueba de integración** (como las de `tests/test_api.py` con `TestClient(app)` y SQLite temporal en `tmp_path`) prueba la colaboración real entre capas: rutas HTTP FastAPI, validación Pydantic, autorización Bearer, lógica de `service.py`, migraciones y restricciones `CHECK` reales de SQLite en `db.py`.

### 4. ¿Qué significa un pipeline verde y qué no garantiza?
Un **pipeline verde** significa que, sobre ese commit concreto y en un entorno limpio reproducible, la instalación de dependencias y las verificaciones automatizadas configuradas (aquí `python -m pytest -q` con 15 pruebas) pasaron sin fallos. **No garantiza** ausencia total de defectos, cobertura de casos no probados, calidad visual en todos los navegadores, rendimiento bajo alta carga ni seguridad completa en producción (por ejemplo, no sustituye el análisis de riesgos arquitectónicos como `RISK-01`).
