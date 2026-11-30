# Secretos y credenciales

## S1. Ningún secreto en un archivo versionado
**Los secretos viven en el almacén del CI o en una bóveda. En el repo solo hay `.env.example` con nombres y valores ficticios; los `.env` reales están en `.gitignore`.**
Por qué: lo que entra al historial de git se considera filtrado aunque se borre después.
Señal: un `.env` aparece en `git ls-files`.

## S2. El archivo de entorno del servidor lo genera el pipeline
**El pipeline une valores no secretos versionados por entorno con los secretos del almacén, valida cada valor (vacío, variable sin resolver, comillas sobrantes), escribe con permisos restringidos (`umask 077`, `0600`) y marca el archivo como "no editar a mano".**
Por qué: el servidor nunca tiene configuración que no esté en una fuente auditable.
Señal: alguien edita el `.env` directamente en el servidor.

## S3. Comparar sin revelar
**Al comparar configuraciones, los secretos se informan solo como igual/distinto. Si la nueva configuración pierde variables respecto de la vigente, el despliegue aborta.**
Por qué: los registros del pipeline se comparten; los valores no.

## S4. Credenciales de servicio, no personales
**Un servicio desatendido usa una cuenta o clave de servicio, no la de una persona. Antes de crear una clave se responde: ¿quién la consume?**
Por qué: cuando la persona se va o rota su clave, el servicio no cae.
Señal: un proceso automático usa el token de un desarrollador.

## S5. Mínimo privilegio, pedido puntual
**A quien administra un entorno ajeno se le pide la acción concreta (crear esta variable, dar este permiso de lectura), no acceso de administrador.**
Por qué: reduce superficie y acelera la aprobación.

## S6. Una fuente por secreto
**Un secreto compartido entre consumidores se define una vez y se deriva; existe un mapa secreto → almacén → consumidores.**
Por qué: rotar significa cambiar un lugar, no buscar copias.

## S7. Credenciales locales cifradas
**Las credenciales que una herramienta local necesita se guardan cifradas con el mecanismo del sistema operativo y las teclea su dueño; nunca se pegan en un chat con un agente.**

## S8. Hallazgos de seguridad por canal restringido
**Un secreto expuesto se reporta al responsable sin copiar el valor, y se rota antes de discutir la causa.**
