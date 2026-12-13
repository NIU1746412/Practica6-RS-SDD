# Guion de defensa - 10 minutos

## Preparacion

Arrancar el proyecto con `instruccions.txt`, abrir http://localhost:5000 y
tener una terminal en la raiz del repositorio. Ensayar entre todos; cada
miembro debe poder relacionar una decision con el requisito y la prueba.

## Recorrido

| Tiempo | Demostracion |
|---|---|
| 0-1 min | Blackjack web, un humano contra el crupier y hasta dos bots. Flask decide; Canvas dibuja. Fichas virtuales y estado en memoria. |
| 1-3 min | SPECIFICATIONS: historia, requisito SOPHIST y escenario Gherkin relacionados. Modelos 4.1/4.2 para crupier/resolucion y 4.5/4.6 para bots. TASKS muestra dependencias y evidencias. |
| 3-6 min | Sin bots: borrar apuesta, dos fichas25, repartir, carta oculta, pedir/plantarse, saldo y resultado. Nueva ronda y activar2bots; observar personalidades y apuestas distintas. Mostrar historial y cancelar/confirmar reinicio. |
| 6-8 min | `python -m pytest test -q`. Mostrar `test/test_crupier_taula.py` para naturales y `test/test_validacio_v3.py` para concurrencia y reinicio oculto. |
| 8-10 min | `git log --oneline`: commits por tarea y tres incrementos. Explicar ampliaciones, decisiones de detalle y limites. Responder preguntas. |

El natural es aleatorio en la demostracion. Para mostrarlo de forma
reproducible, ejecutar `python -m pytest test/test_naturals.py -q` y explicar
las barajas inyectadas en pruebas. No hay un endpoint de produccion para
amanar cartas.

## Preguntas que hay que saber responder

| Pregunta | Regla y evidencia |
|---|---|
| Por que A+6 del crupier no pide? | RF-08: se planta con17suave; GS-05 y test_torn_automatic.py. |
| Por que A+A+9 suma21? | RF-03: maximizar sin pasarse, cada as1u11; GS-03. |
| Cuanto gana un natural apostando11? | RF-18/GS-12: retorno27,5, beneficio16,5. De1000 pasa a1016,5. Enteros en medias fichas evitan errores de float. |
| Que hace cada personalidad? | Seccion2.2, RF-33 y GS-23. Solo mano propia y carta visible; no es una red neuronal ni accede a cartas ocultas. |
| Que pasa si el humano tiene natural y hay bots? | RF-33/34 y GS-28: los turnos pendientes se ejecutan dentro de la peticion inicial; no espera otro clic. |
| Y si el humano se pasa? | RF-34/GS-24: los bots siguen; el crupier juega si queda una mano sin natural ni exceso pendiente de comparacion. |
| Se puede recargar saldo ocultando un bot? | RF-30/GS-29: no; reactivar conserva saldo, contadores y retirada. El reinicio confirmado restablece tambien los ocultos. |
| Que evita pagos dobles? | RNF-07/GS-30: revision creciente, bloqueo por sesion y liquidacion unica. Dos peticiones simultaneas no pagan dos veces. |
| Donde se guarda la carta oculta? | RNF-02: solo en el servidor; la cookie contiene un identificador opaco y el JSON filtra la mano del crupier. |
| Por que tres iteraciones? | Dos de la propuesta inicial y una ampliacion posterior del equipo para bots; se registran por separado en TASKS y Git. |

## Herramientas y limites reales

El proyecto se inicio con OpenCode/BigPickle y continuo con Codex cuando el
equipo agoto el plan gratuito. Explicar esa autoria real; no atribuir todo
a una sola herramienta ni afirmar una validacion docente que no consta.

Las pruebas pytest verifican motor y API. El Canvas y los flujos de navegador
se comprobaron con Chrome a dos tamanos, segun TASKS.md; no son pruebas
pytest del navegador. La sesion se pierde al reiniciar el servidor y no hay
persistencia en disco ni dinero real, conforme al alcance.
