# Ramas y coordinación entre sesiones

## R1. Una tarea = una rama = un worktree
**Cada tarea trabaja en su propia rama y en su propio `git worktree`, hermano de la carpeta principal. La carpeta principal queda en la rama principal.**
Por qué: varias sesiones o agentes trabajan en paralelo sin pisarse archivos ni cambiar la rama de otro.
Señal: dos sesiones editando la misma carpeta; `git stash` usado para "cambiar de tarea".

## R2. Cerrar la tarea limpia su worktree
**Al integrar o descartar la tarea se elimina el worktree y la rama local. Se revisa periódicamente `git worktree list` y se poda (`git worktree prune`).**
Por qué: los worktrees huérfanos acumulan ramas viejas y confunden a los agentes.

## R3. Revisar commits ajenos antes de empujar
**Antes de `git push` a una rama compartida se mira `git log <remoto>/<rama>..HEAD`: solo se empujan commits propios. Lo ajeno se separa (cherry-pick o rebase) o se consulta.**
Por qué: un push arrastra trabajo de otra sesión que su autor aún no validó.

## R4. Nunca revertir lo que no es tuyo
**Antes de un `checkout --`, `reset` o `clean`, se verifica la autoría de los cambios.**
Por qué: en un repo con varias sesiones, un cambio sin commitear puede ser de otra.

## R5. Bloqueos con vencimiento sobre recursos compartidos
**Antes de usar un recurso compartido (entorno QA, pipeline, rama, carpeta) se toma un bloqueo con dueño, motivo y vencimiento. Ocupado = no actuar y coordinar. El bloqueo de un entorno se libera con la evidencia de que quedó sano.**
Por qué: dos despliegues simultáneos a QA invalidan las pruebas de ambos.

## R6. Un solo escritor por registro compartido
**Un tablero, un archivo de estado o un registro compartido tiene un único escritor; los demás reportan hechos con evidencia (commit, corrida, prueba).**
Por qué: elimina escrituras concurrentes y conflictos de versión.

## R7. Push con luz verde a ramas protegidas
**Las ramas que despliegan a PROD exigen PR o autorización explícita; cada autorización vale para un push.**

## R8. Tres copias con reglas distintas
**Si se usa laboratorio: producto (PR + revisión humana + CI completo), laboratorio (integración automática con CI verde) y espejo (solo lectura, sigue al remoto). Lo que no se relaja en ninguna: datos ficticios y todo pasa por PR.**

## R9. Registro de repositorios
**Un registro único declara por repo: carpeta, remoto y rama oficiales, copias no oficiales y si son de solo lectura. Al retomar trabajo manda el nombre del repo, no la carpeta abierta.**
