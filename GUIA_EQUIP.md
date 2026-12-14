# Guía de trabajo del equipo

## Objetivo de este primer commit

Dejar el contexto y el contrato preparados para que todos trabajemos sobre
la misma base. El progreso actual está en TASKS.md. La metodología es
**SDD** (Spec-Driven Development) y el repositorio es `Practica6-RS-SDD`.

La referencia es la práctica 5: especificación como fuente de verdad,
tareas pequeñas, pytest y evolución real en Git. La práctica 6 añade una
aplicación web, diagramas Mermaid y una defensa presencial de 10 minutos.

## Herramientas

El enunciado 6, apartado 2.3, pide desarrollar con **OpenCode (BigPickle)**.
El entorno de la práctica usa VS Code y Docker. Tras agotar el plan gratuito,
el equipo ha solicitado continuar con Codex. TASKS.md y Git registran la
continuación real. No se afirma que OpenCode haya realizado ese trabajo ni
que el profesor haya validado expresamente el cambio de herramienta.

La configuración procede del ZIP docente de opción 2, con puerto 5000.
Actualmente instala las dependencias Python; se ha retirado la instalación
automática de OpenCode al continuar con Codex. La tarea F.1 de TASKS.md
recoge las comprobaciones previstas para el entorno y la entrega.

## Primer día

1. Clonar el repositorio y abrirlo en VS Code siguiendo README.md.
2. Abrir la carpeta en el contenedor con Docker Desktop en marcha.
3. Leer entre todos SPECIFICATIONS.md y comprobar que podemos explicar:
   ases, 17 suave, natural, devolución frente a beneficio, carta oculta,
   revisión de estado, historial, reinicio y las políticas de los bots.
4. Previsualizar los seis bloques Mermaid en GitHub o en VS Code.
5. Si acordamos un cambio, modificar primero la especificación, actualizar
   tareas y hacer un commit documental. No corregir requisitos para ocultar
   un error del código.
6. Consultar TASKS.md y continuar la primera tarea pendiente, sin repetir las completadas.
7. Revisar pruebas y cambios antes de confirmar la siguiente tarea.

## Rutina por tarea

```bash
git pull --ff-only
git status
```

No ejecutar pull con cambios locales sin resolver. Si los hay, guardarlos
en un commit de trabajo o coordinar con el compañero antes de integrar.

Después de generar una tarea: inspeccionar `git diff`, ejecutar las pruebas
que correspondan y marcar la tarea verificada en TASKS.md. Cuando exista la suite:

```bash
python -m pytest test -q
```

Crear un commit por tarea verificada, incluyendo pruebas y TASKS.md. Ejemplo
para la primera tarea, adaptando archivos a los que realmente se hayan creado:

```bash
git add src test TASKS.md
git commit -m "Tasca 1.1 - esquelet Flask i estat inicial"
git push
```

Trabajar con un único responsable de implementación por tarea para evitar
editar ambos TASKS.md o el motor a la vez. El otro revisa especificación,
casos de prueba y comportamiento. Alternar los papeles en tareas siguientes.
Si se usan ramas, integrar con commits que conserven la evolución por tareas.
No generar todos los commits al final ni reconstruir un historial ficticio.

Prompt para continuar después de revisar y registrar una tarea:

```text
He revisat la tasca anterior. Llegeix de nou AGENTS.md, SPECIFICATIONS.md
i TASKS.md. Executa únicament la següent tasca pendent, respectant les
dependències. Verifica-la, actualitza la checklist i atura't en acabar.
```

## Decisiones que hemos concretado

- La propuesta original tenía dos incrementos; ahora el equipo ha acordado
  un tercero dedicado a bots. Implementar y validar v1, después v2 y después v3.
- Saldo inicial 1000 y apuesta mínima 10, conforme al boceto.
- Historial y reinicio ya aparecían en el boceto: ahora tienen reglas y pruebas.
- Atajos D/P son la ampliación nueva elegida por el equipo tras la petición
  de añadir funcionalidad. No se afirma que el profesor los haya validado expresamente.
- Flask guarda el estado en memoria; no hace falta SQLite para la opción 2.
- Se permiten apuestas impares; el pago 3:2 utiliza medias fichas exactas.
- El backend no envía la carta oculta al navegador, aunque JavaScript la solicite.
- La revisión y el bloqueo por sesión evitan cobrar o resolver dos veces
  por doble clic o peticiones de pestañas antiguas.
- Los botones de fichas +10/+25/+50 y Esborrar editan una propuesta local:
  el servidor cobra una única vez al repartir. Se mantiene el campo numérico.
- Se incorporaron glosario y modelos de ronda/dominio tras revisar la
  aportación de un compañero; las decisiones están en REVISION_APORTACION.md.
- La rama NPC-addition aporta hasta dos bots de servidor que comparten mesa
  y baraja con el humano, con saldo propio y personalidades PRUDENT/AGRESSIU.
  El humano sigue controlando su mano; los bots son otros participantes.
- Si el humano recibe natural, la petición inicial resuelve los turnos
  pendientes automáticamente. El crupier solo roba si queda una mano sin
  natural ni exceso que necesite comparación. Véase REVISION_NPC.md.
- Desactivar/reactivar un bot conserva sus datos; el reinicio confirmado
  restablece también los bots ocultos y conserva cuántos están habilitados.

## Revisión antes de la defensa

Ensayar diez minutos: 1 minuto de objetivo y stack, 2 de especificación y
Mermaid, 4 de demostración, 2 de pytest/Git y 1 para explicar ampliaciones.
Preparar una ronda normal, un natural probado con pytest, un reinicio y una
ronda con dos bots. Explicar sus políticas con GS-23 y mostrar regresión con 0 bots.
No añadir al juego un botón para amañar cartas con el fin de hacer la demo.

Todos deben saber localizar qué determina cada comportamiento:

| Pregunta | Dónde responder |
|---|---|
| ¿Por qué el crupier no pide con A+6? | RF-08, GS-05 y diagrama de estados |
| ¿Por qué A+A+9 suma 21? | RF-03 y GS-03 |
| ¿Cuánto devuelve un natural apostando 11? | Sección 2, RF-18 y GS-12: retorno 27,5, beneficio 16,5 |
| ¿Por qué no se filtra la carta oculta? | RNF-02, GS-02 y vista pública de API |
| ¿Por qué un doble clic no cobra dos veces? | RNF-07 y GS-08 |
| ¿Qué se incorporó en cada iteración? | Tabla de versiones, TASKS.md e historial Git |
| ¿Qué hace que cada bot pida o se plante? | Sección 2.2, RF-33, modelo 4.5 y GS-23 |
| ¿Qué ocurre si el humano recibe natural con bots en la mesa? | RF-33/RF-34 y GS-28: ejecución automática sin esperar otro clic |

Los tres incrementos están implementados. Antes de entregar, revisar la
entrada F.1 de TASKS.md, ejecutar las instrucciones y ensayar DEFENSA.md.
