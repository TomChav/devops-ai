---
name: nuevo-mcp
description: Guía la construcción de un servidor MCP gobernado (mínimo privilegio, solo lectura por defecto, auditoría de cada llamada, errores estructurados). Úsala cuando pidan crear, exponer o conectar un sistema a agentes vía MCP, "haz un MCP para…", o revisar uno existente.
---

# Nuevo MCP gobernado

Principio: `../../principios/ia-y-agentes.md` (L10).

## Antes de construir

1. Busca si el sistema ya tiene un MCP oficial. Si existe y cumple las reglas, úsalo.
2. Un MCP = un sistema. Nunca agregues herramientas de otro sistema a un MCP existente.
3. Define la cuenta de servicio con el mínimo permiso necesario (solo lectura salvo que la escritura sea el propósito).

## Reglas de construcción

- **Identidad:** sale de la credencial de quien llama, nunca de un parámetro que el modelo pueda inventar.
- **Escritura:** las herramientas de escritura no se registran si una bandera de configuración no las habilita. Las instrucciones del servidor dicen "SOLO LECTURA" cuando corresponde.
- **Solo lectura en capas** (si hay base de datos): una sola sentencia de lectura por llamada, transacción que siempre se revierte, tope de filas y de tiempo, y cuenta sin permiso de escritura.
- **Auditoría:** cada llamada (también las rechazadas) deja una línea JSON con quién, herramienta, parámetros sin secretos, resultado y duración. Si la auditoría falla, la herramienta sigue.
- **Errores:** las herramientas devuelven `{error, detalle}`, no excepciones.
- **Configuración fuera del código:** taxonomías y listas en archivos que se releen, no constantes.
- **Código común en una librería**, no copiado entre servidores.
- **Salud:** si es HTTP, expone `/health` según `../../plantillas/salud/CONTRATO.md`.
- **Instalación idempotente:** el instalador se puede correr dos veces sin daño y no incluye claves.

## Entrega

Servidor, archivo de configuración de ejemplo sin secretos, instrucciones de instalación y una línea por herramienta: qué hace, si lee o escribe.
