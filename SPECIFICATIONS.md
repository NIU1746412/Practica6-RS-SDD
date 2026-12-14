# SPECIFICATIONS.md - Blackjack

## 1. Abast i iteracions

Joc web de Blackjack amb fitxes virtuals: un jugador contra el crupier i fins
a dos bots. Flask gestiona les regles i l'estat; HTML5 Canvas i JavaScript
representen la taula. Les sessions viuen en memòria i es perden en reiniciar
el servidor. Queden fora diners reals, multijugador humà, dividir parelles,
doblar apostes i assegurança.

| Iteració | Funcionalitats incorporades |
|---|---|
| 1 — v1.0 | Ronda bàsica, baralla, puntuació, carta oculta, demanar, plantar-se, resultat i regles. |
| 2 — v2.0 | Apostes, saldo, naturals, estadístiques, historial, reinici confirmat i atalls D/P. |
| 3 — v3.0 | Fins a dos bots amb personalitats, saldos i resultats independents. |

La proposta inicial tenia dues iteracions; la tercera és l'ampliació de bots
acordada per l'equip. TASKS.md relaciona tasques, requisits, escenaris i
dependències; Git conserva l'evolució. Els requisits següents descriuen la
versió final: RF-31, RF-33 i RF-34 amplien la ronda bàsica quan hi ha bots.
En v1 no hi havia apostes ni tractament especial del natural; amb 0 bots,
v3 conserva el comportament de v2.

## 2. Històries d'usuari

| ID | Iteració | Història |
|---|---|---|
| US-01 | 1 | Com a jugador, vull iniciar una ronda per jugar contra el crupier. |
| US-02 | 1 | Com a jugador, vull demanar cartes o plantar-me per decidir el risc de la meva mà. |
| US-03 | 1 | Com a jugador, vull veure els punts visibles i el resultat per entendre què passa. |
| US-04 | 1 | Com a jugador, vull consultar les regles per aprendre a jugar. |
| US-05 | 2 | Com a jugador, vull compondre o corregir una aposta amb fitxes virtuals i consultar el saldo per gestionar la sessió. |
| US-06 | 2 | Com a jugador, vull que es reconegui el blackjack natural per rebre el pagament corresponent. |
| US-07 | 2 | Com a jugador, vull consultar estadístiques i historial per revisar els meus resultats. |
| US-08 | 2 | Com a jugador, vull reiniciar amb confirmació per començar una sessió nova sense esborrar-la accidentalment. |
| US-09 | 2 | Com a jugador, vull utilitzar el teclat per demanar carta o plantar-me ràpidament. |
| US-10 | 3 | Com a jugador, vull seure en una taula amb jugadors automàtics per tenir una partida més semblant a la d'un casino. |
| US-11 | 3 | Com a jugador, vull que cada bot jugui amb un criteri propi i conegut per comparar les seves decisions amb les meves. |
| US-12 | 3 | Com a jugador, vull veure l'aposta, el saldo i el resultat de cada bot per seguir com els va la sessió. |

## 3. Requisits del sistema — patró SOPHIST

Patró: [condició], el sistema Blackjack ha de [acció o capacitat] [objecte].

### 3.1 Iteració 1

- **RF-01:** El sistema Blackjack ha de proveir al jugador la capacitat d'obrir una taula amb Canvas, controls i estat inicial PREPARADA.
- **RF-02:** Quan s'iniciï una ronda, el sistema Blackjack ha de barrejar 52 cartes úniques i repartir dues cartes per participant, en dues voltes: jugador, bots per seient i crupier.
- **RF-03:** El sistema Blackjack ha de puntuar 2–10 pel seu valor, J/Q/K com 10 i cada as com 1 o 11, triant el màxim total sense superar 21 o el mínim si tots el superen.
- **RF-04:** Durant TORN_JUGADOR, el sistema Blackjack ha de mostrar les mans del jugador i bots, però només la primera carta i els punts visibles del crupier.
- **RF-05:** Quan el jugador demani carta durant el seu torn amb menys de 21 punts, el sistema Blackjack ha d'afegir la carta següent i recalcular els punts.
- **RF-06:** Si el jugador supera 21, el sistema Blackjack ha de donar la seva mà per perduda i tancar el seu torn; la resta de la taula continua segons RF-33 i RF-34.
- **RF-07:** Quan el jugador es planti o arribi a 21 després de demanar, el sistema Blackjack ha de tancar el seu torn i executar els torns automàtics pendents.
- **RF-08:** Durant el torn del crupier, el sistema Blackjack ha de donar-li cartes mentre tingui menys de 17 punts i plantar-lo amb 17 o més, inclòs el 17 suau (amb un as valorat com 11).
- **RF-09:** En comparar una mà sense natural ni excés, el sistema Blackjack ha de declarar victòria si el crupier es passa o té menys punts, empat si té els mateixos i derrota altrament.
- **RF-10:** En resoldre la ronda, el sistema Blackjack ha d'establir RESOLTA, revelar les mans i mostrar punts finals i resultat: Has guanyat, Has perdut o Empat.
- **RF-11:** Quan se seleccioni Nova ronda des de RESOLTA, el sistema Blackjack ha de buidar les mans i tornar a PREPARADA, conservant les dades de sessió.
- **RF-12:** El sistema Blackjack ha de proveir al jugador la capacitat d'obrir i tancar les regles vigents sense modificar el joc.
- **RF-13:** Si una acció és incompatible amb l'estat actual, el sistema Blackjack ha de rebutjar-la amb HTTP 409 sense canvis i desactivar-ne el control a la interfície.

### 3.2 Iteració 2

- **RF-14:** En crear una sessió, el sistema Blackjack ha d'assignar 1000 fitxes, estadístiques a zero, historial buit i aposta proposada de 10.
- **RF-15:** Quan s'iniciï una ronda, el sistema Blackjack ha de validar una aposta entera entre 10 i el saldo, descomptar-la una vegada i impedir-ne la modificació durant la ronda.
- **RF-16:** Si l'aposta manca o és invàlida, el sistema Blackjack ha de rebutjar-la amb HTTP 400 sense modificar dades.
- **RF-17:** Després de repartir, el sistema Blackjack ha de reconèixer com a natural dues cartes As i 10/J/Q/K; dos naturals empaten i un natural guanya qualsevol mà sense natural. El natural del crupier resol immediatament; el del jugador tanca el seu torn segons RF-33.
- **RF-18:** En liquidar cada mà, el sistema Blackjack ha d'abonar una sola vegada el retorn brut: derrota 0, empat 1 × aposta, victòria 2 × aposta o natural guanyador 2,5 × aposta; ha de mostrar el benefici net (retorn menys aposta) i el saldo amb mitges fitxes exactes.
- **RF-19:** En resoldre, el sistema Blackjack ha d'incrementar jugades i victòries/derrotes/empats, comptar naturals i calcular percentatge de victòries amb un decimal (0 sense jugades) i ratxa V/D consecutiva, que un empat posa a zero.
- **RF-20:** En resoldre, el sistema Blackjack ha de registrar una entrada d'historial humà amb número de ronda, punts finals, resultat, natural, aposta, benefici net i saldo; ha de mostrar les més recents primer i conservar-les en nova ronda i recàrrega.
- **RF-21:** Si el saldo és inferior a 10, el sistema Blackjack ha d'impedir apostar i informar del saldo insuficient, mantenint disponibles regles, historial i reinici.
- **RF-22:** Quan se sol·liciti reiniciar fora d'una ronda activa, el sistema Blackjack ha de demanar confirmació; cancel·lar ha de conservar totes les dades sense enviar cap reinici.
- **RF-23:** Quan es confirmi el reinici, el sistema Blackjack ha de restablir RF-14 i PREPARADA; durant una ronda activa ha de rebutjar-lo segons RF-13.
- **RF-24:** Durant el torn del jugador, el sistema Blackjack ha d'executar demanar amb D i plantar-se amb P, sense distingir majúscules; ha d'ignorar repeticions, camps editables, diàlegs i espera HTTP.
- **RF-25:** En PREPARADA, el sistema Blackjack ha de permetre editar l'aposta amb camp numèric i fitxes +10/+25/+50; si una fitxa supera el saldo, ha de conservar la proposta i avisar. Editar no cobra; la proposta inicial i de nova ronda és 10.
- **RF-26:** En PREPARADA, el sistema Blackjack ha de permetre esborrar la proposta a 0 sense canviar el saldo, impedint repartir fins que sigui vàlida.
- **RF-27:** El sistema Blackjack ha de mostrar saldo inicial/actual/previst, balanç respecte de 1000, aposta activa i cartes restants; sense ronda ha d'indicar que la baralla està pendent de repartir.

### 3.3 Iteració 3 — bots

- **RF-28:** En PREPARADA, el sistema Blackjack ha de permetre configurar 0, 1 o 2 bots, inicialment 0, i conservar la configuració fins que es canviï.
- **RF-29:** Si el nombre de bots no és un enter de 0 a 2, el sistema Blackjack ha de rebutjar-lo amb HTTP 400 sense canvis.
- **RF-30:** En crear un bot, el sistema Blackjack ha d'assignar saldo propi de 1000 i personalitat fixa: seient 1 PRUDENT, seient 2 AGRESSIU; amagar-lo o reactivar-lo ha de conservar saldo, comptadors i retirada.
- **RF-31:** En iniciar amb bots, el sistema Blackjack ha de cobrar l'aposta fixa de cada participant (PRUDENT 10, AGRESSIU 50) i repartir segons RF-02; cap aposta es cobra si la petició humana és invàlida.
- **RF-32:** Si un bot no té saldo per a la seva aposta fixa, el sistema Blackjack ha de marcar-lo RETIRAT, sense cobrar-li, repartir-li ni comptar-li rondes.
- **RF-33:** En tancar el torn humà, també per natural, el sistema Blackjack ha de jugar els bots per seient dins la mateixa petició, aplicant la taula següent només amb mà pròpia i carta visible del crupier; amb natural o 21 o més no han de demanar.
- **RF-34:** Si el crupier no té natural, el sistema Blackjack ha de fer-lo jugar només si queda alguna mà sense natural ni excés pendent de comparació; altrament ha de revelar sense robar.
- **RF-35:** En resoldre, el sistema Blackjack ha de liquidar totes les mans una sola vegada segons RF-18, actualitzant cada saldo i comptadors independentment, sense transferir guanys ni pèrdues entre participants.
- **RF-36:** El sistema Blackjack ha de mostrar per bot actiu nom, personalitat, cartes, punts, aposta fixa, saldo i resultat o retirada.
- **RF-37:** En confirmar el reinici, el sistema Blackjack ha de restablir també saldo, comptadors i retirada dels bots amagats, conservant el nombre configurat.
- **RF-38:** Quan hi hagi bots, el sistema Blackjack ha d'incloure a Regles les personalitats, l'ordre de torns i la independència dels saldos.

Una mà és suau si almenys un as compta com 11. En la resta de casos és dura.

| Personalitat | Demana amb mà suau | Demana amb mà dura |
|---|---|---|
| PRUDENT | Total ≤ 17 | Total < 15 |
| AGRESSIU | Total ≤ 18 | Total < 17 si visible 2–6; total < 19 si visible 7–10 o As |

### 3.4 Qualitat i restriccions

- **RNF-01:** El sistema Blackjack ha de gestionar regles i estat amb Python/Flask i representar el joc amb HTML5 Canvas i JavaScript.
- **RNF-02:** El sistema Blackjack ha de conservar al servidor la baralla i la informació oculta, sense enviar la carta oculta ni dades que la revelin a l'API o al DOM.
- **RNF-03:** El sistema Blackjack ha d'aïllar sessions de navegadors diferents i conservar-ne les dades en recarregar durant la vida del servidor.
- **RNF-04:** El sistema Blackjack ha de permetre proves pytest deterministes amb baralles injectades només en proves, sense controls de producció per escollir cartes o resultats.
- **RNF-05:** El sistema Blackjack ha de mostrar cartes i controls llegibles, sense solapaments ni desplaçament horitzontal, a 1280×720 i 390×844.
- **RNF-06:** El sistema Blackjack ha de proporcionar controls HTML etiquetats, focus visible, resum textual de les mans visibles i anuncis de resultat amb aria-live.
- **RNF-07:** El sistema Blackjack ha de serialitzar canvis per sessió i comprovar una revisió creixent, rebutjant peticions obsoletes amb HTTP 409 sense duplicar cobraments ni resultats; la interfície ha de bloquejar controls durant l'espera HTTP.

## 4. Models Mermaid

### 4.1 Crupier — estats, esdeveniments, guardes i accions

Model final, aplicable amb 0, 1 o 2 bots. Les transicions automàtiques
s'executen al servidor dins la petició que tanca el torn humà.

```mermaid
stateDiagram-v2
    [*] --> EsperantRonda
    EsperantRonda --> EsperantParticipants: iniciar [peticio valida] / repartir i ocultar segona carta
    EsperantParticipants --> Finalitzat: repartir [crupier natural] / revelar i liquidar
    EsperantParticipants --> Avaluant: torns_tancats [queda ma sense natural ni exces] / revelar
    EsperantParticipants --> Finalitzat: torns_tancats [cap ma pendent] / revelar i liquidar
    Avaluant --> Demanant: avaluar [punts < 17] / extreure carta
    Demanant --> Avaluant: carta_rebuda / recalcular asos
    Avaluant --> Finalitzat: avaluar [punts >= 17] / comparar i liquidar
    Finalitzat --> EsperantRonda: nova_ronda / buidar mans
```

### 4.2 Bots — estats, esdeveniments, guardes i accions

Cada bot executa aquesta màquina; les guardes de personalitat són les de RF-33.

```mermaid
stateDiagram-v2
    [*] --> Desactivat
    Desactivat --> EsperantRonda: activar_seient [nou o no retirat] / inicialitzar o recuperar saldo i comptadors
    Desactivat --> Retirat: activar_seient [retirada conservada] / recuperar seient sense recarregar saldo
    EsperantRonda --> Desactivat: desactivar_seient / conservar saldo i comptadors
    Retirat --> Desactivat: desactivar_seient / conservar retirada i saldo
    EsperantRonda --> Retirat: iniciar [saldo bot < aposta fixa] / marcar retirat sense repartir
    Retirat --> Retirat: iniciar / romandre fora de la ronda
    Retirat --> EsperantRonda: reiniciar_sessio / restablir saldo 1000
    EsperantRonda --> EsperantRonda: reiniciar_sessio / restablir saldo i comptadors
    Desactivat --> Desactivat: reiniciar_sessio / restablir dades si ja existien
    EsperantRonda --> Apostant: iniciar [saldo bot >= aposta fixa] / descomptar aposta fixa
    Apostant --> EsperantTorn: cartes_rebudes / rebre dues cartes visibles
    EsperantTorn --> Finalitzat: resolucio_natural [crupier amb natural] / comparar naturals i liquidar una vegada
    EsperantTorn --> PlantatNatural: resolucio_natural [ma natural i crupier sense natural] / conservar ma
    EsperantTorn --> Avaluant: torn_bot [sense natural i torn huma tancat] / calcular punts
    Avaluant --> Demanant: avaluar [guarda de personalitat certa i punts < 21] / extreure carta
    Demanant --> Avaluant: carta_rebuda / recalcular asos
    Avaluant --> Plantat: avaluar [punts <= 21 i no cal demanar] / conservar ma
    Avaluant --> Passat: avaluar [punts > 21] / registrar exces
    Plantat --> Finalitzat: tancar_ronda / comparar i liquidar una vegada
    PlantatNatural --> Finalitzat: tancar_ronda / liquidar 2,5 per aposta
    Passat --> Finalitzat: tancar_ronda / liquidar derrota una vegada
    Finalitzat --> EsperantRonda: nova_ronda / buidar ma i conservar saldo i comptadors
    Finalitzat --> EsperantRonda: reiniciar_sessio / restablir saldo i comptadors

    note right of Avaluant
        PRUDENT: suau total <= 17, dura total < 15
        AGRESSIU: suau total <= 18
        AGRESSIU dura: total < 17 si visible de 2 a 6
        AGRESSIU dura: total < 19 si visible 7 o mes o as
    end note

    note right of Passat
        El crupier nomes juga si queda alguna
        ma sense natural ni exces pendent de comparacio
    end note
```

### 4.3 Flux de resolució i liquidació

```mermaid
flowchart TD
    A[Repartir a participants] --> B{Crupier amb natural?}
    B -->|Si| F[Comparar cada ma amb el crupier]
    B -->|No| C[Torn huma si no te natural]
    C --> D[Torns dels bots per seient]
    D --> E{Queda ma sense natural ni exces?}
    E -->|Si| G[Crupier demana fins a 17 o mes]
    E -->|No| H[Revelar sense robar]
    G --> F
    H --> F
    F --> I[Liquidar cada saldo i comptadors una vegada]
    I --> J[Registrar historial huma i estat RESOLTA]
```

## 5. Criteris d'acceptació — Gherkin

Les baralles es controlen només a les proves; les cartes repetides de valor
utilitzen pals diferents. Els casos de motor i API es verifiquen amb pytest;
els de Canvas, teclat i accessibilitat es comproven al navegador.

### GS-01: Taula inicial (RF-01, RNF-01, RNF-06)

```gherkin
Escenari: Taula inicial
  Atès que obro el joc sense sessió
  Quan es carrega la pàgina
  Aleshores veig Canvas, controls, mans buides i estat PREPARADA
```

### GS-02: Repartiment i ocultació (RF-02, RF-04, RNF-02)

```gherkin
Escenari: Repartiment i ocultació
  Atès que la taula està PREPARADA sense bots
  Quan inicio una ronda vàlida sense naturals
  Aleshores es reparteix jugador, crupier, jugador, crupier i queden 48 cartes
  I només la primera carta del crupier és accessible al navegador
```

### GS-03: Puntuació amb asos (RF-03)

```gherkin
Escenari: Puntuació amb asos
  Atès que una mà conté A, A i 9
  Quan se'n calcula la puntuació
  Aleshores suma 21
```

### GS-04: Demanar i passar-se (RF-05, RF-06)

```gherkin
Escenari: Demanar i passar-se
  Atès que és el meu torn amb 18 punts i la carta següent és 5
  Quan demano carta
  Aleshores tinc 23, perdo la mà i es tanca el meu torn
```

### GS-05: Crupier i 17 suau (RF-07, RF-08)

```gherkin
Escenari: Crupier i 17 suau
  Atès que em planto i el crupier té A i 6
  Quan executa el seu torn
  Aleshores es planta amb 17 sense demanar
```

### GS-06: Comparació ordinària (RF-09, RF-10)

```gherkin
Escenari: Comparació ordinària
  Atès que em planto amb 20 i el crupier acaba amb 18 sense naturals
  Quan es resol la ronda
  Aleshores veig RESOLTA, totes les cartes i Has guanyat
```

### GS-07: Nova ronda i regles (RF-11, RF-12)

```gherkin
Escenari: Nova ronda i regles
  Atès que la ronda està RESOLTA
  Quan obro i tanco Regles
  Aleshores les dades no canvien
  Quan selecciono Nova ronda
  Aleshores les mans queden buides en PREPARADA
```

### GS-08: Acció no permesa (RF-13, RNF-07)

```gherkin
Escenari: Acció no permesa
  Atès que la taula està PREPARADA
  Quan envio una petició de demanar carta
  Aleshores rebo HTTP 409 i l'estat no canvia
```

### GS-09: Sessions i recàrrega (RNF-02, RNF-03, RNF-04)

```gherkin
Escenari: Sessions i recàrrega
  Atès que tinc una ronda iniciada
  Quan recarrego la pàgina
  Aleshores recupero la mateixa ronda sense revelar la carta oculta
  I un navegador independent té una sessió nova
```

### GS-10: Aposta validada (RF-14, RF-15, RF-16)

```gherkin
Escenari: Aposta validada
  Atès que tinc 1000 fitxes i la taula està PREPARADA
  Quan aposto 50 i inicio sense naturals
  Aleshores el saldo és 950 i l'aposta activa és 50
  I una aposta inferior a 10, superior al saldo o no entera es rebutja sense canvis
```

### GS-11: Prioritat del natural (RF-17)

```gherkin
Escenari: Prioritat del natural
  Atès que no hi ha bots i rebo A i K davant 10 i 9 del crupier
  Quan s'inicia la ronda
  Aleshores es resol immediatament amb victòria natural
  I dos naturals haurien empatat
```

### GS-12: Liquidació exacta (RF-18)

```gherkin
Escenari: Liquidació exacta
  Atès que començo amb 1000 fitxes i aposto 11
  Quan guanyo amb natural
  Aleshores el retorn és 27,5, el benefici 16,5 i el saldo 1016,5
  I repetir la petició no torna a pagar
```

### GS-13: Estadístiques i historial (RF-19, RF-20)

```gherkin
Escenari: Estadístiques i historial
  Atès que he acabat una victòria, una derrota i un empat
  Quan consulto la sessió
  Aleshores hi ha 3 jugades, 1 victòria, 1 derrota, 1 empat i ratxa 0
  I veig tres entrades d'historial, la més recent primer, conservades en nova ronda
```

### GS-14: Saldo insuficient (RF-21)

```gherkin
Escenari: Saldo insuficient
  Atès que tinc 9,5 fitxes
  Quan preparo una ronda
  Aleshores no puc apostar i veig l'avís de saldo insuficient
  I puc consultar regles i historial o reiniciar
```

### GS-15: Reinici confirmat (RF-22, RF-23)

```gherkin
Escenari: Reinici confirmat
  Atès que no hi ha ronda activa i tinc dades de sessió
  Quan demano reiniciar i cancel·lo
  Aleshores totes les dades es conserven
  Quan demano reiniciar i confirmo
  Aleshores torno a PREPARADA amb saldo 1000, proposta 10 i comptadors i historial buits
```

### GS-16: Teclat (RF-24)

```gherkin
Escenari: Teclat
  Atès que és el meu torn i no hi ha diàlegs ni focus editable
  Quan premo D o P
  Aleshores s'executa respectivament demanar o plantar-se
  I les tecles repetides, durant espera HTTP o amb un diàleg obert no actuen
```

### GS-17: Interfície accessible (RNF-05, RNF-06)

```gherkin
Escenari: Interfície accessible
  Atès que obro el joc a 1280×720 o 390×844
  Quan navego amb teclat i consulto el resultat
  Aleshores les cartes són llegibles, no hi ha desplaçament horitzontal i el focus és visible
  I el resum textual i aria-live comuniquen només informació pública
```

### GS-18: Petició obsoleta i límit de 21 (RF-05, RF-13, RNF-07)

```gherkin
Escenari: Petició obsoleta i límit de 21
  Atès que una acció ja ha incrementat la revisió
  Quan repeteixo la petició amb la revisió anterior
  Aleshores rebo HTTP 409 sense canvis
  I no es pot demanar carta amb 21 punts
```

### GS-19: Compondre l’aposta (RF-25, RF-26)

```gherkin
Escenari: Compondre l’aposta
  Atès que la taula està PREPARADA amb saldo 1000
  Quan esborro la proposta i premo dues fitxes de 25
  Aleshores la proposta és 50 i el saldo continua sent 1000
  I esborrar-la de nou la deixa a 0 i impedeix repartir
```

### GS-20: Indicadors de sessió (RF-27)

```gherkin
Escenari: Indicadors de sessió
  Atès que la taula està PREPARADA amb saldo 1000
  Quan proposo una aposta de 50
  Aleshores el saldo previst és 950 i la baralla està pendent de repartir
  Quan inicio sense bots ni naturals
  Aleshores el saldo és 950, el balanç -50 i queden 48 cartes
```

### GS-21: Configurar bots (RF-28, RF-29, RF-30)

```gherkin
Escenari: Configurar bots
  Atès que la taula està PREPARADA
  Quan configuro 2 bots
  Aleshores apareixen PRUDENT i AGRESSIU amb saldo propi 1000
  I configurar 3 o un valor no enter es rebutja amb HTTP 400 sense canvis
```

### GS-22: Repartiment amb bots (RF-31, RNF-02)

```gherkin
Escenari: Repartiment amb bots
  Atès que hi ha 2 bots amb saldo suficient
  Quan inicio una ronda vàlida sense naturals
  Aleshores es reparteix jugador, PRUDENT, AGRESSIU i crupier en dues voltes
  I queden 44 cartes i la segona del crupier continua oculta
```

### GS-23: Personalitats (RF-33)

```gherkin
Escenari: Personalitats
  Atès que un bot té 17 punts durs i la carta següent és 2
  Quan arriba el seu torn amb carta visible 9 del crupier
  Aleshores PRUDENT es plantaria amb 17 i AGRESSIU demanaria fins a 19
  I amb visible 5, AGRESSIU es plantaria amb 17
```

### GS-24: Crupier amb humà passat (RF-06, RF-34)

```gherkin
Escenari: Crupier amb humà passat
  Atès que l'humà s'ha passat i un bot es planta amb 18 sense natural
  Quan es tanquen els torns dels participants
  Aleshores el crupier juga perquè queda una mà pendent de comparació
  I si totes les mans tinguessin natural o excés, revelaria sense robar
```

### GS-25: Liquidació i retirada (RF-32, RF-35)

```gherkin
Escenari: Liquidació i retirada
  Atès que AGRESSIU té 30 fitxes, insuficients per apostar 50
  Quan s'inicia i resol una ronda vàlida
  Aleshores AGRESSIU queda RETIRAT sense cartes, cobrament ni nova jugada
  I cada participant rep el seu resultat i saldo independentment
```

### GS-26: Presentació dels bots (RF-36, RF-38, RNF-05, RNF-06)

```gherkin
Escenari: Presentació dels bots
  Atès que hi ha 2 bots actius
  Quan consulto la taula, el resum textual i Regles
  Aleshores veig les dades públiques de cada bot i les polítiques de personalitat
  I s'expliquen l'ordre de torns i els saldos independents
```

### GS-27: Compatibilitat sense bots (RF-28, RF-34)

```gherkin
Escenari: Compatibilitat sense bots
  Atès que configuro 0 bots
  Quan jugo una ronda
  Aleshores només participen jugador i crupier amb les regles de v2
  I si el jugador es passa, el crupier revela sense robar
```

### GS-28: Natural humà amb bots (RF-17, RF-33, RF-34, RF-35)

```gherkin
Escenari: Natural humà amb bots
  Atès que hi ha 1 bot PRUDENT, saldos 1000 i aposta humana 10
  I la baralla comença per A, 10, 9, K, 5, 7, 2
  Quan s'inicia la ronda
  Aleshores la mateixa petició resol: humà natural, bot 15 i crupier 18
  I els saldos finals són 1015 per a l'humà i 990 per al bot
```

### GS-29: Persistència i reinici dels bots (RF-28, RF-30, RF-37)

```gherkin
Escenari: Persistència i reinici dels bots
  Atès que dos bots tenen dades modificades
  Quan els amago i els reactivo
  Aleshores conserven saldo, comptadors i retirada
  Quan confirmo el reinici amb només un habilitat
  Aleshores tots dos es restableixen, també l'amagat, i continua un bot habilitat
```

### GS-30: Mutacions atòmiques (RF-29, RF-31, RF-35, RNF-07)

```gherkin
Escenari: Mutacions atòmiques
  Atès que és el torn humà amb 2 bots
  Quan arriben dues peticions de plantar-se amb la mateixa revisió
  Aleshores només una resol la taula i l'altra retorna HTTP 409
  I cada mà cobra i compta una vegada i l'historial rep una sola entrada
```
