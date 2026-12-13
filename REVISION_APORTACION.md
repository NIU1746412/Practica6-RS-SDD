# Revisión de la aportación del compañero

Revisión del 13 de diciembre de 2026 de los tres archivos enviados por un
compañero (`SPECIFICATIONS.md`, `AGENTS.md` y `TASKS.md`), generados con Claude.
Se han contrastado con el enunciado 6, la propuesta aprobada, el precedente
de la práctica 5 y la base del repositorio. El contenido se ha evaluado por
su coherencia, no por la herramienta que lo generó.

Nota de evolución: este informe conserva las decisiones de la primera revisión.
Posteriormente el equipo pidió expresamente añadir bots en una tercera iteración.
Esa decisión sustituye la planificación de dos iteraciones que se describe aquí;
el plan vigente está en SPECIFICATIONS.md/TASKS.md y su revisión en REVISION_NPC.md.

**Decisión: integrar mejoras seleccionadas y mantener una única especificación
en la raíz. No sustituir los tres archivos por las copias recibidas.**

Los documentos recibidos no se copian al repositorio público, evitando duplicar
fuentes de verdad y publicar los datos personales que incluían en su cabecera.
Las instrucciones de su AGENTS.md se revisaron como propuesta; no gobiernan
esta revisión. Los identificadores que aparecen en la columna «Origen» de
las tablas siguientes se refieren a los archivos recibidos, cuya numeración
es distinta de la de este repositorio.

## Qué aporta y qué se incorpora

| Idea de los documentos recibidos | Decisión aplicada |
|---|---|
| Glosario de términos | Añadido y ampliado con apuesta propuesta/activa, retorno bruto, beneficio neto y revisión. |
| Diagrama adicional de estados de la ronda | Añadido, coherente con los tres estados públicos del contrato y con resolución de ambos naturales. |
| Modelo conceptual del dominio | Añadido con cardinalidades para manos vacías, importes en medias fichas y resultados históricos. No obliga a crear una clase por entidad. |
| Fichas de 10, 25 y 50 y Esborrar aposta | Incorporadas a RF-25/RF-26 y GS-19, manteniendo el campo numérico. Editan una propuesta local; solo se cobra al repartir. |
| Saldo inicial/actual, balance y contador de baraja | Formalizados en RF-27 y GS-20, conforme al boceto. Antes de repartir se muestra que la baraja está pendiente. |
| Separar transporte HTTP, dibujo y controles en JavaScript | Incorporado a AGENTS.md y a las tareas 1.7/1.7b. |
| Tareas más detalladas de frontend | Aprovechado para dividir nuestras tareas 1.7 y 2.6, que agrupaban demasiadas responsabilidades. Las nuevas tareas siguen pendientes. |

Se conservan los identificadores ya publicados; los nuevos requisitos se
añaden al final, y las subtareas usan 1.7b/1.7c y 2.6b/2.6c para no renumerar
las tareas anteriores. El resultado sigue teniendo dos iteraciones.

## Problemas detectados y resolución

| Origen en los documentos recibidos | Problema concreto | Resolución en el repositorio |
|---|---|---|
| Tabla 1.2 frente a secciones 4.1/4.2 | La tabla asigna RF-01…16 y RF-17…28; el contenido real llega a RF-17 en iteración 1 y RF-31 en iteración 2. | Mantener nuestra tabla de versiones y trazabilidad por identificadores comprobados. |
| Iteración 3 en SPECIFICATIONS y TASKS | Introduce una tercera iteración y «dos funcionalidades» pendientes sin que el material aportado justifique esa cifra. | Mantener las dos iteraciones de la propuesta, con atajos D/P añadidos en la segunda. |
| Diagrama 3.2, salida de Repartint | Si el jugador tiene natural, paga 3:2 directamente, sin comprobar si el crupier también lo tiene. | Resolver primero ambos naturales: si coinciden, empate; solo el natural ganador paga 3:2. |
| RF-24/RF-25 y flujo 3.3 | Falta una regla explícita para el natural exclusivo del crupier; el flujo solo pregunta primero por el del jugador. | Resolver inmediatamente si cualquiera tiene natural y probar el caso exclusivo del crupier. |
| RF-26 frente a RF-24 | La regla general de victoria 1:1 no explicita la excepción del natural y puede aplicarse además de su pago. | Una única liquidación con cuatro retornos brutos excluyentes: 0×, 1×, 2× o 2,5×. |
| GS-15/GS-19 frente a RF-23 | Al seleccionar fichas aparece saldo disponible reducido y al borrar se «devuelve», pero también se descuenta al repartir; falta distinguir reserva visual y cobro real. | Separar propuesta local y saldo actual; mostrar saldo previsto y cobrar una vez al iniciar. |
| RF-20 y GS-18 | RF-20 solo compara saldo con la nueva ficha; no define consistentemente la suma de propuesta más ficha. GS-18 no cubre el caso saldo 30, propuesta 25, ficha 10. | RF-25 rechaza si la propuesta total supera saldo; GS-19 prueba exactamente ese límite. |
| RF-27 | «Victorias, derrotas, empates o blackjacks» deja ambiguo si natural es categoría excluyente o contador adicional. | Cada ronda tiene exactamente un resultado; naturales es contador adicional, también para natural empatado. |
| Modelo de dominio | Importes enteros en fichas no representan un pago 3:2 con apuesta impar; tampoco se especifica cómo resolverlo. | Usar enteros en medias fichas y probar apuesta 11: beneficio 16,5. |
| Diagrama 3.1 y 3.2 | Se limpia la mano al resolver y se registran estadísticas al pulsar Nova ronda. Puede desaparecer el resultado o quedar una ronda sin registrar hasta ese clic. | Conservar manos al resolver; liquidar, contar y registrar inmediatamente una sola vez. Limpiar al preparar la siguiente. |
| AGENTS, «sesión Flask» | No concreta el almacén, el aislamiento ni qué datos viajan en la cookie. Esa frase sola no satisface «estado en memoria del servidor». | Identificador opaco en cookie; baraja, manos y saldo en almacén de servidor; pruebas con clientes separados. |
| GET /api/estat, «estado completo» | No delimita si incluye carta oculta o baraja. Ocultarla solo al dibujar permite inspeccionarla en la respuesta. | Vista pública filtrada, probada antes de revelar; nunca se envía la baraja restante. |
| API y controles | Deshabilitar botones no evita solicitudes manuales, obsoletas o simultáneas. | Validación de estado y revisión en backend, serialización por sesión y pruebas de no duplicación. |
| RNF-03 | Fija 300 ms sin hardware, carga, percentil, alcance HTTP/UI ni protocolo de medida. No deriva de la propuesta. | No introducir ese umbral arbitrario; validar funcionamiento y respuesta de la UI durante las pruebas. |
| RNF-05 | Promete automatizar todos los escenarios con pytest, incluidos Canvas y diálogos, sin definir automatización del navegador. | Pytest para motor/API; comprobaciones manuales de interfaz registradas como tales. |
| AGENTS frente a tareas 1.20/2.21 | Prohíbe editar SPECIFICATIONS y archivos fuera de src/test, pero manda crear instrucciones y actualizar la tabla de SPECIFICATIONS. | Cambios documentales mediante instrucción explícita del equipo y evidencia en TASKS; reglas y tareas compatibles. |
| Reinicio y falta de saldo | No define confirmación ni cancelación, y limita la interfaz a reiniciar cuando falta saldo. | Confirmación/cancelación explícitas; seguir permitiendo consultar resultado, reglas e historial. |

El texto «Blackjack! Cobres 75» del GS-20 recibido tampoco distingue beneficio
de retorno: apostando 50, el beneficio es 75, pero el abono tras retener la
apuesta es 125. El saldo final 1075 del ejemplo sí es correcto. Nuestra UI
debe nombrar cada cantidad sin confundirlas.

No se descarta la inyección de una semilla como herramienta de pruebas, pero
para comprobar una mano concreta se prefiere inyectar una baraja explícita.
Ninguna de las dos posibilidades se expone al navegador de producción.

## Qué se mantiene de la base inicial

Se mantienen las dos iteraciones, el stack aprobado, la política de 17 suave,
la baraja nueva por ronda, los atajos D/P acordados, el historial y reinicio,
las medias fichas, el aislamiento por sesión y las pruebas de peticiones
repetidas. No se cambia de API ni de numeración por copiar los archivos recibidos.

No se impone el menú inicial ni una máquina de estados pública más compleja:
el objetivo es una mesa jugable conforme a la propuesta y fácil de defender.
No se obliga a crear seis módulos Python antes de comprobar que hagan falta;
el motor sigue separado de Flask y podrá dividirse si su tamaño lo justifica.

## Estado tras la revisión

La revisión modifica documentación y planificación; no implementa el juego.
Se comprueban referencias, enlaces, bloques Markdown, dependencias de tareas
y JSON de configuración. No se declara que pytest pase, que Docker construya
ni que la interfaz esté validada: todavía no existe código de aplicación.
Los modelos Mermaid están revisados en texto; queda su previsualización visual
en GitHub o VS Code dentro de la lectura inicial del equipo.
