# Aceptación — completar en el repo destino

Proyecto: Fibonalgge (fibonalgge-mal-e01/v1)
Commit de baseline: el clon local tras el autosync, antes de los cambios de paridad
Origen: Linux (POSIX) → Destino: Windows nativo (`win32`, CPython 3.12)
Procedencia de plantillas: `CrossPlatform-Parity/templates/PARITY_ACCEPTANCE.md`

## Adaptaciones (contrato + adaptador, sin duplicar el producto)

1. `fibonalgge/platform_metrics.py` (nuevo). Contrato `max_rss_kib()`: pico de RSS
   del proceso en KiB, misma unidad en Linux/macOS/Windows. El adaptador Windows
   usa `GetProcessMemoryInfo` (ctypes); `experiment.py` ya no importa `resource`.
2. `fibonalgge/experiment.py`. `resolve_repo_path()` resuelve las rutas del corpus
   contra la raíz tolerando alias de carpeta (p. ej. `Malbolge-PureEpoch` vs
   `PureEpoch-2026-10-25`) y el override `ISYCO_SIBLING_PATH_<NAME>`;
   `mb_ref_path()` añade el sufijo `.exe` en Windows; `environment()` usa el mismo
   resolvedor. Un único código, una sola búsqueda, mismo archivo en ambos sistemas.
3. `tests/test_vm.py`. Usa `resolve_repo_path`; el directorio temporal ya no se
   fuerza a `/tmp/opencode` (no existe en Windows): `TemporaryDirectory()` usa el
   temporal del sistema en cada plataforma.

## Resultados

| Caso/contrato | Windows nativo | Evidencia |
| --- | --- | --- |
| `max_rss_kib()` sin `resource` | DEMONSTRATED | `fibonalgge/platform_metrics.py` |
| Rutas del corpus con alias de hermana | DEMONSTRATED | `experiment.resolve_repo_path` |
| Oráculo C `mb_ref` | DEMONSTRATED (`.exe`) | `experiment.mb_ref_path` |
| Temporal del sistema | DEMONSTRATED | `tests/test_vm.py` |
| Suite completa | **22 passed, 1 skipped, 25 subtests** | `python -m pytest -q tests` |

Antes: `22 passed` con 2 fallos (`resource` y `../Malbolge-PureEpoch`).
Restricciones de seguridad que no pueden degradarse: ninguna; el experimento sólo
produce métricas de proceso y trazas deterministas.

Veredicto: **PASS** — la suite pasa en Windows sobre el mismo núcleo; los cambios
son adaptadores nativos, no código duplicado.