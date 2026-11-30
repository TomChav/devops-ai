---
name: configurar-repo
description: Prepara un repositorio para usar devops-ia creando su archivo .devops-ia.json (entornos, ruta de salud, comandos de prueba y despliegue, carpeta de migraciones). Úsala cuando digan "configura devops-ia en este repo", cuando otra skill de devops-ia no encuentre .devops-ia.json, o al incorporar un repo nuevo al flujo QA/PROD.
---

# Configurar un repo para devops-ia

El plugin no trae datos de ningún entorno. Cada repo declara los suyos en `.devops-ia.json`, en su raíz. Sin ese archivo, las skills preguntan y los ganchos de PROD no actúan.

## Pasos

1. Si ya existe `.devops-ia.json`, muéstralo y pregunta qué cambiar. No lo sobrescribas.
2. Infiere lo que puedas del repo antes de preguntar:
   - Rama principal: `git symbolic-ref refs/remotes/origin/HEAD` o la rama actual.
   - CI: `.github/workflows/` → `github-actions`; `azure-pipelines*.yml` → `azure-pipelines`; `.gitlab-ci.yml` → `gitlab`.
   - Ruta de salud: busca rutas `health`, `healthz`, `status` en el código.
   - Comandos de prueba: `package.json` (scripts), `pyproject.toml`, `Makefile`.
   - Migraciones: carpetas `migrations`, `migraciones`, `db/`.
3. Pregunta solo lo que no se pueda inferir, en una sola tanda: URLs de QA y PROD, y los **marcadores de PROD** (hosts, nombres de base, contextos de clúster) que identifican un comando que toca producción.
4. Copia `../../plantillas/devops-ia.example.json` a `.devops-ia.json` y completa los valores. Elimina la clave `$comentario`.
5. Verifica que el archivo no contenga secretos (solo URLs, nombres y comandos).
6. Recomienda versionar `.devops-ia.json`: es configuración, no secreto.

## Resultado

Muestra el archivo final y una línea por pieza que ahora se activa en este repo (ganchos de PROD, cierre con verificación de salud, skills de despliegue).
