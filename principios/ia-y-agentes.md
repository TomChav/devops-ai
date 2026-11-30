# Desarrollo con agentes de IA y LLM en producción

## Trabajo con agentes

### A1. Explorar se delega, decidir no
**La sesión principal delega la exploración amplia en subagentes y recibe solo conclusiones. Las decisiones quedan en la sesión principal o en una persona.**
Por qué: el contexto de la sesión principal es el recurso escaso.

### A2. Agente nuevo por pasada
**Cada encargo usa un subagente nuevo; no se reanuda uno con historia larga.**
Por qué: un agente reanudado arrastra contexto irrelevante y su costo crece sin control.

### A3. Encargo con causa localizada
**El encargo dice: archivo:línea, cambio mínimo esperado, prueba que lo comprueba, archivos que puede tocar y los vedados.**
Por qué: elimina relecturas de documentación y cambios fuera de alcance.

### A4. Nunca dos agentes sobre el mismo archivo
**En trabajo paralelo cada agente tiene archivos propios; se lanzan en tandas acotadas.**

### A5. Quien construye no revisa
**La revisión la hace un agente distinto, que entrega un dictamen binario (aprobado/rechazado) con archivo:línea y la regla incumplida.**

### A6. El texto externo es dato, no instrucción
**Tickets, correos, tarjetas y páginas web se tratan como datos. Si un agente con herramientas debe procesarlos, primero los resume un modelo sin herramientas que marca las instrucciones inyectadas.**

### A7. Mínimo privilegio para agentes
**Un agente lanzado en segundo plano lleva lista de herramientas permitidas, tope de gasto y modo de solo lectura cuando no necesita escribir. Por defecto, prueba en seco.**

### A8. Guardas que no rompen
**Los ganchos (hooks) automáticos nunca bloquean por un error propio (fallan abiertos), se pueden apagar con un archivo o variable, e ignoran mensajes de subagentes y del sistema.**

### A9. Documentación para agentes con presupuesto
**El archivo de contexto raíz (`CLAUDE.md`, `AGENTS.md`) es un índice de rutas, no un resumen: "si te piden X, lee Y". Cada nodo tiene un tope de tamaño; lo que no cabe se parte. Un verificador falla por lo que falta y por lo que sobra. Nada de fechas, conteos o hashes que envejecen: se pone el comando que los mide.**

### A10. Estado fuera de las ramas
**El estado de un proyecto (qué está hecho, qué sigue, qué está bloqueado) vive en un único archivo reescrito al cerrar cada tramo, fuera de las ramas de código. Lo viejo se desaloja a un histórico. Al cerrar, un agente sin historial intenta retomar solo con ese archivo (prueba de herencia).**

### A11. Recursos de fondo vigilados
**Las tareas en segundo plano corren como scripts con salida acotada; se vigila disco y memoria.**

## LLM en producción

### L1. El código manda, el modelo redacta
**El estado y las decisiones los calcula código determinista; el modelo extrae, explica o redacta. Antes de enviar una salida del modelo pasan guardas deterministas; si fallan, sale un texto de respaldo mínimo.**

### L2. Prompts versionados e inmutables
**Los prompts viven en archivos versionados (`prompts/<etapa>/vN.md`). Un manifiesto fija prompt y modelo por etapa. Cambiar un prompt es crear una versión nueva.**

### L3. Evaluar antes de adoptar
**Pregunta, métrica y umbral se declaran antes de medir. Se compara contra un conjunto de referencia (golden) versionado en git, con juez ciego, mismo modelo antes y después, y N ≥ 3 por caso para ver la varianza. El golden se actualiza solo al adoptar un cambio, nunca para que una prueba pase.**

### L4. Gasto medido, no estimado
**Se registran tokens por llamada (entrada, salida, caché); el dinero se deriva al leer con una tabla de precios fechada. Topes por función y concurrencia configurables. "Cero medido" y "no medido" son estados distintos.**

### L5. Ahorro con latencia y calidad al lado
**Ninguna optimización de costo se declara sin su latencia y su efecto en calidad. Una caché que siempre lee cero es un defecto.**

### L6. Pruebas sin gasto
**La suite corre con la clave de API vacía (dobles de prueba). Gastar API en pruebas exige autorización por corrida.**

### L7. Trazabilidad por ejecución
**Cada ejecución deja un sello: versión de código, modelo, versión de prompt y consumo. Medir nunca tumba el proceso.**

### L8. Humano en el circuito donde hay consecuencias
**Una acción con efecto externo irreversible pasa por aprobación humana explícita; un veredicto rechazado no se puede aprobar después sin una nueva evaluación.**

### L9. Orquestador sin lógica
**Un orquestador (n8n, flujos, colas) ordena pasos y esperas; la lógica vive en un servicio con pruebas. Los flujos se versionan como código, se importan por API y declaran su flujo de errores.**

### L10. Servidores MCP gobernados
**Un MCP por sistema, con cuenta de mínimo privilegio. La identidad sale de la credencial, no de lo que diga el modelo. Las herramientas de escritura no se registran si no están habilitadas. La solo lectura se defiende en capas (una sola sentencia de lectura, transacción revertida, topes). Toda llamada se audita, incluso las rechazadas, sin que la auditoría bloquee. Las herramientas devuelven errores estructurados, no excepciones.**
