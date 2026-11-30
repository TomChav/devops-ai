# n8n (u otro orquestador visual) como código

Principio: L9 (`principios/ia-y-agentes.md`).

- **El JSON del flujo en git es la fuente de verdad.** El servidor se actualiza desde git, no al revés.
- **Exportar limpio:** al exportar se eliminan los campos de instancia (`versionId`, `updatedAt`, `createdAt`, metadatos de ejecución) para que el diff muestre solo cambios reales. El nombre del archivo es el `id` del flujo, para reimportar sin duplicar.
- **Importar por API con script**, nunca a mano por la interfaz.
- **Cada flujo declara su flujo de errores** (`settings.errorWorkflow`) y ese flujo tiene credenciales válidas; si no, falla en silencio.
- **El orquestador ordena, no decide:** la lógica y los binarios viven en un servicio con pruebas; el flujo lo llama por HTTP con un identificador.
- **Credenciales en el gestor del orquestador**, referenciadas por nombre; nunca en el JSON exportado.
- **Auditoría de deriva:** periódicamente se compara lo que corre en el servidor con lo versionado. El endpoint de salud del orquestador responde antes de que los webhooks estén registrados: verifica los webhooks, no solo la salud.
