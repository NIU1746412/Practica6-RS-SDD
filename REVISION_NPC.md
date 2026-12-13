# Revisión de NPC-addition

Revisión de la rama `NPC-addition`, a partir del commit `d36d9f2`, el
13 de diciembre de 2026. La rama añadía documentación a SPECIFICATIONS.md
y TASKS.md; no contenía código de aplicación ni pruebas ejecutables.

**Decisión: integrar la aportación con correcciones documentales, manteniendo
una tercera iteración explícita y pendiente de implementación.**

## Alcance que se conserva

La aportación ya define la tercera iteración: hasta dos bots que comparten
mesa y baraja con el jugador humano, con personalidades PRUDENT y AGRESSIU,
apuestas fijas de 10 y 50, saldo individual y decisiones deterministas.
El jugador humano sigue tomando sus decisiones: los bots ocupan otros
asientos. Con cero bots se conserva el comportamiento de v2.

Se mantienen US-10 a US-12, RF-28 a RF-38 y las diez tareas 3.1 a 3.9,
incluida 3.8b. No se renumera la base existente ni se empieza a implementar.

## Correcciones antes de integrar

| Hallazgo en la rama recibida | Cambio aplicado |
|---|---|
| Si el humano recibe natural, no queda claro qué petición ejecuta los bots. Esperar que se plante puede bloquear la ronda. | El mismo POST de inicio ejecuta los turnos pendientes y retorna RESOLTA, sin exigir otro clic. |
| «Alguna mano activa sin pasarse» incluye naturales, aunque estos no necesitan un turno del crupier. | Se define mano pendiente de comparación: sin natural ni exceso. Solo esas manos hacen que el crupier robe; si tiene natural se resuelve inmediatamente. |
| No se cubren todos los casos de natural con varios participantes. | GS-28 prueba natural humano, exclusivo de bot, de todos y del crupier; también se exige humano pasado con bot natural. |
| Activar asigna 1000 y desactivar libera el asiento; contradice que un retirado continúe así hasta reiniciar. | Los asientos guardan sus datos al ocultarlos. Reactivar o repetir configuración no recarga saldo ni borra estadísticas. |
| Reiniciar solo menciona asientos activos. | El reinicio confirmado restablece todos los bots ya creados, incluidos los ocultos, conservando el número habilitado. |
| Dos salidas desde Finalitzat compiten entre volver a esperar y retirarse. | La retirada se comprueba al iniciar la siguiente ronda. Hasta Nova ronda se conserva el resultado visible. |
| Los pagos de bots parecen no poder modificar nunca datos del jugador, pero la resolución global necesariamente liquida también su mano. | Se distingue independencia de importes de resolución de mesa: todos se liquidan una vez, cada uno según su resultado, dentro de una mutación atómica. |
| No se especifica qué puntos del crupier registra el historial si el humano se pasa pero un bot sigue. | La misma petición completa la mesa y registra los puntos finales del crupier en la entrada humana. |
| Se afirma que el JSON con cero bots es idéntico a v2, aunque incorpora `bots`. | Se conserva el comportamiento de los campos anteriores y se permite el nuevo `bots: []`. |
| La API no concreta datos de retirados, asientos ocultos o apuesta activa frente a apuesta fija. | Se definen campos públicos, estados, manos vacías, resultados null y apuesta cobrada 0 para retirados. La apuesta fija se etiqueta por personalidad. |
| Faltan casos de reactivación, peticiones simultáneas y aislamiento de bots entre clientes. | Añadidos GS-29/GS-30, límites de saldo y validación estricta, incluyendo booleanos y números JSON decimales. |
| README y guía siguen hablando de dos iteraciones, y F.1 depende de 2.8. | Documentos actualizados a tres iteraciones; F.1 depende de 3.9. AGENTS impide anticipar funcionalidades de v3. |

Los modelos base 4.1 a 4.4 se conservan como documentación de v1/v2. Se
aclara que las reglas ampliadas de 2.2 y 11 y los modelos 4.5/4.6 gobiernan
v3 con bots. La secuencia incluye las ramas de natural inicial y ejecución
automática; no presupone que todo inicio devuelva TORN_JUGADOR.

Los bots deciden únicamente a partir de su mano y la carta visible del
crupier. No reciben la carta oculta ni el orden de la baraja como entrada
de la política. Tener acceso del servidor a esos datos no justifica usarlos
para tomar decisiones.

## Verificación de esta revisión

- 38 requisitos funcionales y 7 de calidad/restricciones, con IDs únicos.
- 30 grupos de escenarios Gherkin y 32 tareas, todas pendientes.
- Referencias y dependencias de tareas comprobadas; entrega tras 3.9.
- Seis bloques Mermaid revisados en texto, enlaces locales y JSON del contenedor comprobados.
- Las 14 filas de GS-23 comprobadas mediante cálculo de puntuación, suavidad
  y número de robos; pagos de GS-25 y prefijos de cartas GS-24/GS-28 revisados.
- Comprobación de diferencias de Git antes de integrar.

Estas comprobaciones verifican la documentación y sus ejemplos. No se ha
ejecutado pytest ni validado el juego en navegador: todavía no hay
implementación. La previsualización visual de los diagramas y las pruebas
de aplicación siguen formando parte de las tareas del equipo.

La ampliación a una tercera iteración es una decisión posterior del equipo.
El informe REVISION_APORTACION.md conserva el contexto histórico de la base
de dos iteraciones; no debe interpretarse como el plan vigente.
