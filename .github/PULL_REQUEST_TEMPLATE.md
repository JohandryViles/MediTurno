## Descripción del cambio
<!-- Describe brevemente qué agrega o corrige este Pull Request -->

## Tipo de cambio
- [ ] Nueva funcionalidad (`feat`)
- [ ] Corrección de vulnerabilidad / bug (`fix`)
- [ ] Reglas SAST / Pruebas de seguridad (`sec`)
- [ ] Documentación / Configuración (`chore`)

## Checklist de Seguridad (Shift-Left & DoD)
- [ ] El código fue analizado localmente con `pre-commit` (Gitleaks, Semgrep, Ruff).
- [ ] No existen credenciales, tokens ni llaves privadas hardcodeadas.
- [ ] Todas las consultas SQL usan parámetros vinculados (*prepared statements*).
- [ ] Se validan permisos y propiedad del recurso en cada endpoint (prevención de IDOR).
- [ ] Las entradas del usuario están sanitizadas y validadas en el backend.
- [ ] Se agregaron o actualizaron pruebas en `tests/security/` si aplica.
- [ ] Si este PR corrige un fallo o incidente, se registró en `docs/lecciones_aprendidas.csv`.