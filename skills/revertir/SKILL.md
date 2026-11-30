---
name: revertir
description: Revierte un entorno (QA o PROD) a la versión anterior conocida y verifica que la reversión quedó sana. Úsala cuando digan "revierte", "rollback", "vuelve a la versión anterior", "deshaz el despliegue", o cuando la verificación de un despliegue falle.
---

# Revertir

Principios: `../../principios/despliegue-y-reversion.md` (D3, D4, D7), `../../principios/entornos-y-promocion.md` (E6, E8).

Revertir PROD exige la misma orden explícita que promover.

## Pasos

1. **Daño en curso (E8).** Si el servicio está produciendo daño (escrituras erróneas, datos expuestos), primero apágalo o pásalo a solo lectura con el interruptor del entorno, y después revierte.
2. **Ubicar la versión destino.** Lee el commit actual en `salud.ruta`. La destino es la versión anterior registrada por el despliegue (`.anterior`, historial del entorno en el CI o la etiqueta previa del artefacto). Confírmala antes de seguir.
3. **Ensayo.** Si `comandos.revertir` tiene modo de ensayo, córrelo primero y muestra qué cambiaría.
4. **Ejecutar.** Corre `comandos.revertir` (o redespliega el artefacto de la versión destino por el pipeline, nunca reconstruyéndolo).
5. **Verificar.** La salud debe responder con el commit destino. Si no, informa: el entorno quedó en estado desconocido y requiere una persona.
6. **Datos.** Si el despliegue revertido escribió datos, la reversión de código no los deshace. Lista lo escrito y propone la corrección como cambio de datos con ensayo → ejecutar → verificar (D7).
7. **Da cuenta** (skill `dar-cuenta`, evento `produccion` o `qa`, evidencia: versión antes/después + salud). Si quedó en estado desconocido, el evento es `bloqueo` y nombra quién lo destraba.

## Resultado

Versión antes y después, evidencia de salud y si quedan datos por corregir.
