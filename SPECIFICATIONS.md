# SPECIFICATIONS.md - Blackjack

## 1. Visió, abast i evolució

Blackjack és un joc web per a un jugador contra un crupier automàtic.
Flask és l'autoritat de les regles i de l'estat; Canvas representa la taula.
L'objectiu del jugador és superar el crupier sense passar de 21.
Les fitxes són virtuals. No hi ha registre, diners reals, multijugador humà,
divisió de parelles, doble aposta ni assegurança.

| Versió | Funcionalitats incorporades |
|---|---|
| v1.0 | Ronda bàsica, baralla, puntuació, carta oculta, demanar, plantar-se, crupier, resultat, regles, Canvas |
| v2.0 | Aposta, saldo, natural 3:2, estadístiques, historial, reinici confirmat, atalls D/P |
| v3.0 | Taula amb jugadors bot: seients configurables, personalitats PRUDENT i AGRESSIU, saldos independents, torn automàtic abans del crupier |

Els identificadors de requisits i escenaris són estables. v2.0 amplia v1.0
i v3.0 incorpora bots després de validar v2.0. No s'anticipen funcionalitats
d'increments posteriors. Els commits per tasca registren l'evolució real
i TASKS.md recull el progrés, les dependències i la traçabilitat.

## 2. Decisions de detall

- Baralla nova de 52 cartes a cada ronda: 4 pals i 13 valors, sense comodins
  ni cartes repetides. Repartiment altern: jugador, crupier, jugador, crupier.
- 2-10 valen el seu número; J/Q/K valen 10; cada as val 1 o 11. Es tria
  el màxim total que no supera 21; si tots superen 21, el mínim total.
- El crupier demana amb menys de 17 i es planta amb qualsevol 17, inclòs
  el suau (amb almenys un as comptat com 11).
- v1.0 no distingeix natural: qualsevol 21 segueix les regles ordinàries.
  Un jugador amb 21 després de demanar passa automàticament al crupier.
  Amb 21 inicial pot plantar-se; no pot demanar més cartes.
- v2.0: natural = exactament dues cartes, un as i una carta de valor 10.
  Després del repartiment, si alguna mà és natural, es revelen les dues
  mans i es resol immediatament. Dos naturals empaten; un natural guanya
  a qualsevol mà sense natural, inclòs un 21 de tres o més cartes.
- Saldo inicial: 1000 fitxes. Aposta: enter entre 10 i el saldo disponible.
  Es permet qualsevol enter d'aquest rang, inclosos senars.
- L'aposta proposada s'edita al navegador: camp numèric i botons de fitxa
  +10, +25 i +50; `Esborrar aposta` la deixa a 0. Seleccionar o esborrar
  no modifica el saldo del servidor. La UI diferencia saldo actual de
  saldo que quedaria si s'apostés l'import proposat. Només repartir cobra.
  L'aposta proposada inicial i després de preparar una nova ronda és 10.
  Amb 0 es pot editar però no repartir. La confirmació de reinici també la torna a 10.
- Internament els imports s'expressen en mitges fitxes enteres per evitar
  errors de coma flotant; la interfície mostra fitxes (p. ex. 1015 o 1012,5).
  En aquest document les quantitats i exemples s'expressen en fitxes.
- L'aposta es descompta una sola vegada en iniciar la ronda. Retorn brut:
  derrota 0, empat 1 × aposta, victòria ordinària 2 × aposta, natural
  guanyador 2,5 × aposta. El benefici net és retorn brut menys aposta.
- Estadístiques: jugades, victòries, derrotes, empats i naturals del jugador.
  Un natural també compta com victòria o empat segons el resultat.
  Percentatge de victòries = 100 × victòries / jugades, amb un decimal;
  sense jugades és 0,0%. Ratxa: V o D consecutives; un empat la posa a 0.
- Historial complet de la sessió actual, més recent primer: número de ronda,
  punts finals, resultat, natural del jugador, aposta, benefici net i saldo final.
  En passar-se el jugador es revela la mà inicial del crupier sense fer-lo jugar.
- No hi ha persistència entre reinicis del servidor. Cada navegador obté
  una sessió independent amb identificador opac en cookie HttpOnly/SameSite=Lax;
  l'estat, la baralla i les cartes ocultes viuen en memòria del servidor.
  Les pestanyes del mateix navegador comparteixen sessió i es sincronitzen
  consultant l'estat; no hi ha actualització en temps real entre pestanyes.
- Una nova ronda es prepara conservant saldo/estadístiques/historial. Reiniciar
  sessió és una altra acció: exigeix confirmació i restableix tot a l'inici.
  Reiniciar durant una ronda activa no està permès.

### 2.1 Glossari

| Terme | Significat |
|---|---|
| Sessió | Conjunt de rondes d'un navegador fins al reinici explícit o del servidor. |
| Ronda | Repartiment, decisions i resolució única, amb liquidació a v2. |
| Mà suau | Mà amb almenys un as valorat com a 11 sense superar 21. |
| Natural | Dues cartes inicials que sumen 21; no equival a qualsevol 21. |
| Aposta proposada | Import editable al navegador abans de repartir, encara no cobrat. |
| Aposta activa | Import validat i descomptat pel servidor en iniciar la ronda. |
| Retorn brut | Import que el servidor abona en resoldre, incloent la devolució de l'aposta. |
| Benefici net de ronda | Retorn brut menys aposta activa. |
| Balanç de sessió | Saldo actual menys 1000; durant una ronda inclou l'aposta ja descomptada. |
| Revisió | Número creixent d'estat que invalida peticions antigues. |
| Bot | Jugador controlat pel servidor que ocupa un seient de la taula i juga amb saldo propi. |
| Seient | Posició fixa d'un bot; determina l'ordre de repartiment, de torn i la seva personalitat. |
| Personalitat | Conjunt de guardes deterministes que decideixen si un bot demana carta o es planta. |
| Aposta fixa | Import que un bot aposta cada ronda, determinat per la seva personalitat. |
| Seient habilitat | Seient inclòs pel nombre de bots configurat, encara que pugui estar retirat per saldo. |
| Participant de ronda | Jugador o bot habilitat que ha pogut apostar i ha rebut cartes. |
| Mà pendent de comparació | Mà participant sense natural ni excés que necessita el total final del crupier. |

### 2.2 Decisions de la taula amb jugadors bot (v3.0)

- La taula admet 0, 1 o 2 bots. El nombre s'escull mentre la taula està
  `PREPARADA` i es conserva fins que es torni a canviar. El valor inicial
  d'una sessió és 0 bots: amb 0 bots el comportament és el de v2.0.
- Canviar el nombre de bots només habilita o amaga seients. La primera
  activació crea el saldo 1000 i els comptadors a zero; desactivar i reactivar
  conserva saldo, comptadors i retirada. Repetir el mateix nombre tampoc els
  restableix. Només el reinici confirmat restableix tots els bots ja creats,
  inclosos els amagats, conservant el nombre configurat.
- Els seients són fixos i no es poden reordenar: seient 1 és el bot `PRUDENT`
  i seient 2 és el bot `AGRESSIU`. Activar 1 bot activa el seient 1.
- Ordre de repartiment amb bots: jugador, bots participants per ordre de
  seient i crupier, en dues voltes; s'ometen retirats i seients desactivats.
  Amb 0 bots l'ordre és exactament el de la secció 2.
- Ordre de torns: primer el jugador, després cada bot per ordre de seient i
  finalment el crupier. El servidor resol els torns dels bots dins de la
  mateixa petició que tanca el torn del jugador; el navegador no hi intervé.
- Personalitat `PRUDENT`: aposta fixa de 10 fitxes. Amb mà suau demana mentre
  el total no superi 17; amb mà dura demana mentre el total sigui inferior a 15.
- Personalitat `AGRESSIU`: aposta fixa de 50 fitxes. Amb mà suau demana mentre
  el total no superi 18; amb mà dura demana mentre el total sigui inferior a 17
  si la carta visible del crupier val de 2 a 6, i inferior a 19 si val 7 o més
  o és un as. Cap bot demana carta amb 21 punts o més.
- Cada bot té un saldo propi de 1000 fitxes, independent del jugador. Els seus
  imports i comptadors es liquiden separadament dels del jugador; l'historial
  de la secció 2 continua registrant només la mà humana. Compartir la baralla
  pot canviar les cartes i els resultats respecte d'una ronda sense bots;
  això no és una transferència de fitxes entre participants.
- Si en iniciar una ronda el saldo d'un bot és inferior a la seva aposta fixa,
  el bot queda `RETIRAT`: conserva el seient, no aposta ni rep cartes, i es
  mostra com a retirat fins que es reiniciï la sessió. No incrementa comptadors
  per rondes que no juga. Un saldo exactament igual a l'aposta fixa sí permet jugar.
  Si el saldo baixa del mínim en liquidar, conserva `RESOLT` i el resultat
  fins a Nova ronda; es comprova la retirada en intentar iniciar la següent.
- Els bots es liquiden amb el mateix retorn brut que el jugador, naturals inclosos.
- Si no té natural, el crupier executa el seu torn només si, acabats els torns
  dels participants, queda una mà pendent de comparació. Les mans amb natural
  o que s'han passat no necessiten que el crupier demani. Si no en queda cap,
  revela les dues cartes i es resol sense robar. Amb 0 bots reprodueix v2.0.
- Naturals amb bots: si el crupier té natural, es revelen totes les mans i la
  ronda es resol immediatament, com a v2.0. Si el crupier no té natural, cada
  mà natural queda plantada i cobra 2,5 × la seva aposta en resoldre, però la
  ronda continua per als participants sense natural. Si el jugador té natural,
  no se li exigeix cap acció: el servidor executa bots i possible torn del
  crupier dins del mateix POST /api/ronda i retorna `RESOLTA`. Si el jugador
  no té natural, continua `TORN_JUGADOR`, encara que algun bot sí que en tingui.
  Si tots tenen natural, es resol en repartir sense cap robatori addicional.
- Tots els retorns, comptadors i entrades d'historial s'apliquen atòmicament
  en tancar la ronda global. Amb bots, passar-se no liquida la mà humana abans
  de conèixer els punts finals del crupier: la mateixa petició resol la taula
  i RF-20 registra aquests punts finals, encara que el jugador ja hagi perdut.
- Les cartes dels bots són públiques des del repartiment. La segona carta del
  crupier continua sent l'única informació amagada al navegador.
- Els comptadors d'un bot es limiten a jugades, victòries, derrotes i empats.
  `jugades = victories + derrotes + empats`; un natural guanyador compta com
  victòria i dos naturals com empat. No es manté historial separat dels bots.
- La baralla de 52 cartes és compartida per tota la taula: amb 2 bots el
  repartiment inicial consumeix 8 cartes si tots dos poden apostar.
  En general consumeix `2 × (2 + nombre de bots participants)` cartes.
- Els bots no juguen rondes per si sols: es necessita una aposta humana
  vàlida. RF-21 continua bloquejant repartir si el jugador no té saldo.
  Les decisions són deterministes i només usen la mà pròpia i la carta visible
  del crupier; no consulten la carta oculta ni l'ordre de la baralla.

## 3. Històries d'usuari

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

## 4. Models Mermaid

Els models 4.1 a 4.4 documenten la base v1/v2 sense bots. En v3 amb bots,
les ampliacions de 2.2 i 11 substitueixen les condicions de finalització
immediata per natural o excés del jugador; 4.5 i 4.6 modelen aquesta ampliació.

### 4.1 Crupier automàtic: estats, esdeveniments, guardes i accions

`resolucio_natural` només existeix a v2.0. Les transicions són del servidor;
el navegador no decideix si el crupier ha de demanar. La resposta HTTP pot
contenir el resultat final de totes les transicions automàtiques.

```mermaid
stateDiagram-v2
    [*] --> EsperantRonda
    EsperantRonda --> EsperantJugador: iniciar [peticio valida] / repartir i ocultar segona carta
    EsperantJugador --> Revelant: resolucio_natural [v2 i algun natural] / revelar ma
    EsperantJugador --> Revelant: jugador_es_passa [punts jugador > 21] / revelar ma
    EsperantJugador --> Revelant: plantar_se [torn jugador] / revelar ma
    EsperantJugador --> Revelant: jugador_arriba_21 [despres de demanar] / revelar ma
    Revelant --> Finalitzat: avaluar [algun natural en v2 o jugador > 21] / resoldre sense demanar
    Revelant --> Avaluant: avaluar [cap natural resolutiu i jugador <= 21] / calcular punts
    Avaluant --> Demanant: avaluar [punts < 17] / extreure carta
    Demanant --> Avaluant: carta_rebuda / recalcular asos
    Avaluant --> Plantat: avaluar [17 <= punts i punts <= 21] / conservar ma
    Avaluant --> Passat: avaluar [punts > 21] / registrar exces
    Plantat --> Finalitzat: comparar / resoldre ronda
    Passat --> Finalitzat: resoldre / guanya jugador
    Finalitzat --> EsperantRonda: nova_ronda / preparar taula
```

### 4.2 Flux de resolució i liquidació

```mermaid
flowchart TD
    A[Comprovar mans] --> B{v2 i algun natural?}
    B -->|Si| C{Tots dos naturals?}
    C -->|Si| E[Empat]
    C -->|No| D{Natural del jugador?}
    D -->|Si| N[Victoria natural]
    D -->|No| L[Derrota]
    B -->|No| F{Jugador supera 21?}
    F -->|Si| L
    F -->|No| G[Jugar crupier fins a 17 o mes]
    G --> H{Crupier supera 21?}
    H -->|Si| V[Victoria ordinaria]
    H -->|No| I{Comparar punts}
    I -->|Jugador major| V
    I -->|Iguals| E
    I -->|Jugador menor| L
    V --> J[Finalitzar una sola vegada]
    N --> J
    E --> J
    L --> J
    J --> K[En v2: retornar fitxes, actualitzar estadistiques i historial]
```

### 4.3 Estats públics de la ronda

Els estats del crupier de 4.1 són interns; la UI només rep aquests tres
estats. En v1, iniciar no necessita aposta ni resol naturals. Les accions
de liquidar/registrar només s'executen a v2, en entrar a RESOLTA, mai en
prémer Nova ronda. Les peticions obsoletes es rebutgen abans de transitar.

```mermaid
stateDiagram-v2
    [*] --> PREPARADA
    PREPARADA --> TORN_JUGADOR: iniciar [valid i sense natural resolutiu] / repartir
    PREPARADA --> RESOLTA: iniciar [v2 i algun natural] / repartir, revelar, liquidar i registrar
    TORN_JUGADOR --> TORN_JUGADOR: demanar [total resultant < 21] / afegir carta
    TORN_JUGADOR --> RESOLTA: demanar [total resultant > 21] / revelar i resoldre derrota
    TORN_JUGADOR --> RESOLTA: demanar [total resultant == 21] / executar crupier i resoldre
    TORN_JUGADOR --> RESOLTA: plantar_se / executar crupier i resoldre
    RESOLTA --> PREPARADA: nova_ronda / buidar mans i conservar sessio
    PREPARADA --> PREPARADA: reiniciar [v2 i confirmat] / restablir sessio
    RESOLTA --> PREPARADA: reiniciar [v2 i confirmat] / restablir sessio
```

Les guardes de `demanar` descriuen la puntuació calculada després d'extreure
la carta. La precondició abans d'extreure-la sempre és tenir menys de 21.

### 4.4 Model conceptual del domini

Complementa el comportament sense imposar un fitxer o classe per entitat.
Els camps d'imports i estadístiques són de v2. La visibilitat pertany a
la vista pública de la ronda; una carta no té un atribut global `oculta`.

```mermaid
classDiagram
    class Sessio {
        string identificador
        int revisio
        int saldo_meitats
    }
    class Ronda {
        string estat
        int aposta_meitats
    }
    class Baralla {
        int cartes_restants
    }
    class Ma {
        punts() int
        es_suau() bool
        es_natural() bool
    }
    class Carta {
        string pal
        string valor
    }
    class Estadistiques {
        int jugades
        int victories
        int derrotes
        int empats
        int naturals
    }
    class ResultatRonda {
        int numero
        string resultat
        int benefici_net_meitats
        int saldo_final_meitats
    }
    Sessio "1" *-- "0..1" Ronda
    Sessio "1" *-- "1" Estadistiques
    Sessio "1" *-- "0..*" ResultatRonda : historial
    Ronda "1" *-- "1" Baralla
    Ronda "1" *-- "2" Ma : jugador i crupier
    Baralla "1" o-- "0..52" Carta : pendents
    Ma "1" o-- "0..*" Carta : repartides
```

Cada carta d'una ronda és a la baralla pendent o a una sola mà, mai a dos
llocs simultàniament. La taula PREPARADA pot tenir mans buides; els resultats
de l'historial només existeixen després de resoldre.

### 4.5 Jugadors bot: estats, esdeveniments, guardes i accions

Model de v3.0. Cada seient actiu té una instància d'aquesta màquina d'estats.
Les transicions de configuració es produeixen a PREPARADA. Les de joc les
executa el servidor en repartir o en tancar el torn humà, segons 2.2;
el navegador mai decideix si un bot demana carta. Les guardes de
`Avaluant` depenen de la personalitat del seient i de la carta visible del crupier.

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

### 4.6 Seqüència d'una ronda amb bots

Model opcional de v3.0. Si l'humà té natural, l'automatisme acaba dins de
POST /api/ronda. En cas contrari acaba en la petició que tanca el seu torn.
La carta oculta només s'envia quan la ronda és RESOLTA; la baralla mai s'envia.

```mermaid
sequenceDiagram
    participant N as Navegador
    participant F as Flask
    participant M as Motor
    participant B as Bots actius
    participant C as Crupier
    N->>F: POST /api/ronda amb aposta i revisio
    F->>M: validar revisio, estat i aposta
    M->>M: barrejar baralla nova de 52 cartes
    M->>B: cobrar aposta fixa o marcar retirat sense repartir
    M->>M: repartir participants i crupier en dues voltes
    alt Crupier amb natural
        M->>C: revelar sense robar
    else Crupier sense natural
        opt Jugador sense natural
            M-->>F: vista publica sense carta oculta
            F-->>N: TORN_JUGADOR amb bots visibles
            N->>F: plantar o demanar fins a tancar el torn
            F->>M: validar revisio i tancar torn huma
        end
        loop Per cada bot participant sense natural per ordre de seient
            loop Mentre la guarda de personalitat exigeixi demanar
                M->>B: avaluar nomes ma propia i carta visible
                B-->>M: demanar carta
                M->>M: extreure carta i recalcular asos
            end
        end
        alt Queda una ma pendent de comparacio
            M->>C: executar torn fins a 17 o mes
            C-->>M: punts finals del crupier
        else Nomes naturals o mans passades
            M->>C: revelar sense robar
        end
    end
    M->>M: liquidar i registrar cada participant una sola vegada
    M-->>F: resultats del jugador i de cada seient
    F-->>N: estat RESOLTA amb saldos i comptadors actualitzats
```

## 5. Requisits de l'increment 1

Patró emprat: [condició temporal o lògica], el sistema Blackjack ha de
[acció autònoma / proveir al jugador la capacitat de ...] [objecte i detall].

- **RF-01:** El sistema Blackjack ha de proveir al jugador la capacitat
  d'obrir la taula al navegador amb un Canvas, controls i estat inicial `PREPARADA`.
- **RF-02:** Quan el jugador iniciï una ronda des de `PREPARADA`, el sistema
  Blackjack ha de barrejar una baralla nova de 52 cartes úniques i repartir
  dues cartes a cada participant en l'ordre definit a la secció 2.
- **RF-03:** El sistema Blackjack ha de calcular la puntuació de cada mà
  aplicant els valors de cartes i l'ajust d'asos de la secció 2.
- **RF-04:** Mentre l'estat sigui `TORN_JUGADOR`, el sistema Blackjack ha de
  mostrar les cartes del jugador i només la primera del crupier, amb els
  punts visibles del crupier i un revers per a la segona carta.
- **RF-05:** Quan el jugador demani carta amb menys de 21 punts durant
  `TORN_JUGADOR`, el sistema Blackjack ha d'afegir a la seva mà la següent
  carta de la baralla i recalcular-ne la puntuació.
- **RF-06:** Si el jugador supera 21, el sistema Blackjack ha de revelar
  la mà del crupier i resoldre la ronda com a derrota sense donar-li més cartes.
- **RF-07:** Quan el jugador es planti durant `TORN_JUGADOR` o arribi a 21
  després de demanar carta, el sistema Blackjack ha de revelar la mà del
  crupier i executar el seu torn automàtic segons RF-08.
- **RF-08:** Durant el torn del crupier, el sistema Blackjack ha de donar-li
  cartes mentre tingui menys de 17 punts i plantar-lo amb 17 o més, inclòs 17 suau.
- **RF-09:** En acabar el torn del crupier sense que el jugador s'hagi passat,
  el sistema Blackjack ha de declarar victòria si el crupier supera 21 o té
  menys punts, empat si té els mateixos i derrota si té més punts sense passar-se.
- **RF-10:** En resoldre una ronda, el sistema Blackjack ha d'establir
  `RESOLTA`, mostrar les mans i punts finals, i indicar `Has guanyat`,
  `Has perdut` o `Empat` segons el resultat.
- **RF-11:** Quan el jugador seleccioni `Nova ronda` des de `RESOLTA`, el
  sistema Blackjack ha de preparar una taula buida en estat `PREPARADA`.
- **RF-12:** El sistema Blackjack ha de proveir al jugador la capacitat
  d'obrir i tancar el panell `Regles` sense alterar la ronda ni les seves cartes.
  El panell ha de descriure les regles vigents a la versió implementada.
- **RF-13:** Si es rep una acció incompatible amb l'estat actual, el sistema
  Blackjack ha de rebutjar-la amb HTTP 409 i `Accio no permesa`, sense modificar
  l'estat; la interfície ha de desactivar els controls que executen aquesta acció.

## 6. Requisits de l'increment 2

- **RF-14:** En crear una sessió, el sistema Blackjack ha d'assignar un saldo
  de 1000 fitxes, zero estadístiques, historial buit i aposta proposada de 10 fitxes.
- **RF-15:** Quan el jugador iniciï una ronda des de `PREPARADA`, el sistema
  Blackjack ha de validar que l'aposta sigui un enter entre 10 i el saldo,
  descomptar-la una vegada i impedir-ne la modificació durant la ronda.
  Aquest requisit amplia RF-02; en v2.0 iniciar exigeix una aposta vàlida.
- **RF-16:** Si l'aposta manca o no és vàlida, el sistema Blackjack ha de
  retornar HTTP 400 i `Aposta invalida`, sense repartir ni alterar cap dada.
- **RF-17:** Després del repartiment inicial, si alguna mà és natural, el
  sistema Blackjack ha de revelar les mans i resoldre immediatament segons
  la prioritat de naturals de la secció 2, abans de permetre accions del jugador.
  Aquest requisit amplia RF-07 i RF-09 per a v2.0.
- **RF-18:** En resoldre una ronda, el sistema Blackjack ha d'abonar una
  única vegada el retorn brut definit a la secció 2 i mostrar el benefici net
  i saldo resultant sense arrodonir mitges fitxes.
- **RF-19:** En resoldre una ronda, el sistema Blackjack ha d'incrementar
  jugades i exactament un comptador de victòria/derrota/empat, comptar el
  natural del jugador i actualitzar percentatge i ratxa segons la secció 2.
- **RF-20:** En resoldre una ronda, el sistema Blackjack ha d'afegir una
  única entrada a l'historial amb tots els camps de la secció 2, i conservar
  historial, saldo i estadístiques en preparar la ronda següent.
- **RF-21:** Si el saldo és inferior a 10, el sistema Blackjack ha de mostrar
  `Saldo insuficient. Reinicia la sessio per continuar.` i impedir apostar,
  mantenint disponibles el resultat, les regles, l'historial i el reinici.
- **RF-22:** Quan el jugador sol·liciti reiniciar des de `PREPARADA` o
  `RESOLTA`, el sistema Blackjack ha de demanar confirmació amb `Reiniciar
  la sessio? Es perdran el saldo, les estadistiques i l'historial actuals.`;
  si cancel·la, ha de conservar totes les dades sense enviar cap reinici.
- **RF-23:** Quan el jugador confirmi el reinici, el sistema Blackjack ha
  de restablir RF-14 i `PREPARADA`; si hi ha una ronda activa, ha de rebutjar
  el reinici aplicant RF-13.
- **RF-24:** Quan el jugador premi D o P durant `TORN_JUGADOR`, el sistema
  Blackjack ha d'executar respectivament demanar carta o plantar-se, amb les
  mateixes validacions que els botons; fora d'aquest estat, amb un diàleg
  obert, amb focus en un camp editable o en un esdeveniment de tecla repetida,
  ha d'ignorar aquestes tecles. Distingir majúscules de minúscules no és necessari.
- **RF-25:** Mentre la taula sigui `PREPARADA`, el sistema Blackjack ha de
  proveir al jugador la capacitat d'incrementar l'aposta proposada amb fitxes
  de 10, 25 i 50; si la proposta resultant supera el saldo actual, ha de
  conservar-la sense canvis i mostrar `Aposta superior al saldo disponible`.
- **RF-26:** Mentre la taula sigui `PREPARADA`, el sistema Blackjack ha de
  proveir al jugador la capacitat d'esborrar l'aposta proposada, deixant-la
  a 0 sense modificar el saldo del servidor.
- **RF-27:** El sistema Blackjack ha de mostrar el saldo inicial, el saldo
  actual, el balanç de sessió, l'aposta activa i les cartes restants de la
  ronda; abans del primer repartiment i després de Nova ronda ha de mostrar
  `Baralla: pendent de repartir`, sense afirmar que existeixi una baralla activa.

## 7. Requisits de qualitat i restriccions

- **RNF-01:** El sistema Blackjack ha de gestionar regles i estat en Python/Flask
  i representar taula i cartes amb HTML5 Canvas i JavaScript sense frameworks.
- **RNF-02:** El sistema Blackjack ha de mantenir la baralla i la informació
  oculta al servidor; abans de revelar-la, no ha d'incloure a l'API ni al DOM
  el valor, pal, total real o indicadors que permetin deduir la carta oculta.
- **RNF-03:** El sistema Blackjack ha d'aïllar les dades entre sessions de
  navegadors diferents i conservar-les en recarregar durant la vida del servidor.
- **RNF-04:** El sistema Blackjack ha de permetre proves pytest deterministes
  injectant una baralla controlada només a les proves, sense oferir al navegador
  la possibilitat d'escollir cartes, saldo o resultat.
- **RNF-05:** El sistema Blackjack ha de mostrar taula i controls sense solapaments
  ni desplaçament horitzontal a viewports 1280×720 i 390×844; el Canvas ha de
  redimensionar-se conservant cartes llegibles i proporcions.
- **RNF-06:** El sistema Blackjack ha de proveir botons HTML amb etiquetes i
  focus visible, un resum textual de les mans visibles i un resultat anunciat
  amb `aria-live`, complementant la representació del Canvas.
- **RNF-07:** El sistema Blackjack ha de serialitzar les mutacions de cada
  sessió i comprovar una revisió d'estat per rebutjar peticions repetides o
  obsoletes amb HTTP 409, sense repartir, cobrar o comptar dues vegades.
  El client ha de bloquejar els controls mentre esperi una resposta.

## 8. Contracte web per generar codi coherent

Aquest contracte és una decisió de disseny de l'equip. Les proves han de
verificar comportament i dades observables, sense dependre de funcions privades.

| Mètode i ruta | Funció | Increment |
|---|---|---|
| GET / | HTML, controls i Canvas | 1 |
| GET /api/estat | Vista pública de la sessió; inicialitza si no existeix | 1 |
| POST /api/ronda | Iniciar; en v2 afegeix `aposta` en fitxes enteres | 1, ampliat en 2 |
| POST /api/demanar | Demanar carta | 1 |
| POST /api/plantar | Plantar-se i resoldre crupier | 1 |
| POST /api/nova-ronda | Preparar taula després del resultat | 1 |
| POST /api/reiniciar | Reiniciar sessió després de confirmació a la UI | 2 |

Tots els POST són JSON i porten `revisio`, enter retornat per l'últim estat.
L'ordre de validació és: JSON i revisió vàlids (400), revisió actual i acció
compatible (409), aposta vàlida si correspon (400). Els errors de format
generals mostren `Peticio invalida`; cap error modifica la sessió existent.
Una revisió absent o de tipus booleà no és un enter vàlid. Una petició d'inici
sense sessió prèvia es rebutja (409); GET /api/estat la inicialitza.

Una resposta correcta retorna HTTP 200 i la vista pública: `estat`, `revisio`,
`jugador` (cartes i punts), `crupier` (només cartes visibles, punts visibles,
`ocultes`), `resultat` (null mentre no estigui resolta). A `PREPARADA`, mans
buides i punts 0; `cartes_restants` és null, i en una ronda activa o resolta
és el nombre de cartes no repartides, sense enviar-ne identitats.
`estat` extern és `PREPARADA`, `TORN_JUGADOR` o `RESOLTA`;
el torn automàtic del crupier és intern a una petició. Cada mutació correcta
incrementa la revisió una vegada; GET no la incrementa. Reiniciar també la
incrementa: no la retorna a zero, per invalidar peticions antigues.

En v2 la resposta afegeix `saldo_meitats`, `aposta_meitats` (0 a PREPARADA),
`estadistiques` i `historial`. Tots els imports de resposta són enters en
mitges fitxes i els noms han d'incloure `_meitats`. La baralla restant i
el seu ordre mai s'envien. El resultat distingeix `victoria`, `derrota`,
`empat` i el motiu (natural, excés o comparació). El servidor no accepta
imports ni cartes de la vista pública com a autoritat.

## 9. Criteris d'acceptació Gherkin

Les baralles indicades són dades injectades a les proves del servidor.
La notació de mans mostra valors; cada cas utilitza pals que eviten duplicats.
Cada fila d'un esquema s'executa amb una sessió nova. Les comprovacions
de la UI són manuals; pytest cobreix motor i HTTP.

### GS-01: Taula inicial (RF-01, RNF-01, RNF-06)
```gherkin
Escenari: Obrir el joc
  Atès que el navegador no té sessió
  Quan el jugador obre / i consulta /api/estat
  Aleshores veu la taula Canvas i controls HTML accessibles
  I l'estat és PREPARADA, les mans són buides i els punts són 0
```

### GS-02: Repartiment i ocultació (RF-02, RF-04, RNF-02)
```gherkin
Escenari: Iniciar una ronda
  Atès que la taula està PREPARADA
  I la baralla controlada comença per 10, 9, 7, K
  Quan el jugador inicia la ronda
  Aleshores té 10 i 7 amb 17 punts
  I veu el 9 del crupier, 9 punts visibles i una carta oculta
  I la resposta no conté el valor K, el seu pal ni el total real del crupier
  I queden 48 cartes úniques al servidor i l'estat és TORN_JUGADOR
```

### GS-03: Puntuació amb asos (RF-03)
```gherkin
Esquema de l'escenari: Calcular punts
  Atès que una mà conté <cartes>
  Quan es calcula la puntuació
  Aleshores el resultat és <punts>
  Exemples:
    | cartes    | punts |
    | A, K      | 21    |
    | A, 6      | 17    |
    | A, A, 9   | 21    |
    | A, A, 9, K| 21    |
    | A, 6, K   | 17    |
    | K, Q, 2   | 22    |
```

### GS-04: Demanar i passar-se (RF-05, RF-06)
```gherkin
Esquema de l'escenari: Afegir una carta
  Atès que és TORN_JUGADOR amb mà <ma> i la següent carta és <carta>
  Quan el jugador demana carta
  Aleshores la seva mà té <punts> punts i l'estat és <estat>
  I si supera 21 perd i el crupier revela sense demanar
  Exemples:
    | ma    | carta | punts | estat        |
    | 5, 6  | 3     | 14    | TORN_JUGADOR |
    | 10, 8 | K     | 28    | RESOLTA      |
```

### GS-05: Torn del crupier i 17 suau (RF-07, RF-08)
```gherkin
Esquema de l'escenari: Plantar el crupier
  Atès que el jugador té 18 punts durant TORN_JUGADOR
  I el crupier té <ma> i les següents cartes són <cartes>
  Quan el jugador es planta
  Aleshores el crupier acaba amb <punts> punts i ha demanat <nombre> cartes
  Exemples:
    | ma    | cartes | punts | nombre |
    | 10, 6 | 2      | 18    | 1      |
    | A, 6  | K      | 17    | 0      |
    | 10, 7 | 2      | 17    | 0      |
    | A, 5  | K, 2   | 18    | 2      |
```
L'última fila comprova el recàlcul de l'as: després de K encara té 16
i ha de demanar el 2 abans de plantar-se a 18.

### GS-06: Resolució ordinària (RF-09, RF-10)
```gherkin
Esquema de l'escenari: Comparar mans finals sense naturals
  Atès que el jugador no s'ha passat i el crupier ha acabat
  Quan es comparen <jugador> i <crupier> punts
  Aleshores el resultat és <resultat> i l'estat és RESOLTA
  Exemples:
    | jugador | crupier | resultat |
    | 18      | 22      | victoria |
    | 20      | 18      | victoria |
    | 18      | 18      | empat    |
    | 18      | 20      | derrota  |
  I es mostren totes les cartes, punts i missatge corresponent
```

### GS-07: Nova ronda i regles (RF-11, RF-12)
```gherkin
Escenari: Preparar i tornar a jugar
  Atès que una ronda està RESOLTA
  Quan el jugador prem Nova ronda
  Aleshores la taula queda PREPARADA i buida
  Quan inicia una altra ronda
  Aleshores es fa servir una baralla nova completa abans de repartir

Escenari: Consultar regles sense canvis
  Atès que hi ha una ronda en qualsevol estat
  Quan el jugador obre i tanca Regles
  Aleshores veu les regles vigents i l'estat del servidor no canvia
```

### GS-08: Accions no permeses i peticions repetides (RF-13, RNF-07)
```gherkin
Esquema de l'escenari: Rebutjar accions fora de torn
  Atès que l'estat és <estat>
  Quan es demana <accio> amb revisió actual
  Aleshores la resposta és 409 amb Accio no permesa i cap dada canvia
  Exemples:
    | estat        | accio       |
    | PREPARADA    | demanar     |
    | PREPARADA    | plantar     |
    | PREPARADA    | nova-ronda  |
    | TORN_JUGADOR | ronda       |
    | TORN_JUGADOR | nova-ronda  |
    | RESOLTA      | demanar     |
    | RESOLTA      | plantar     |
    | RESOLTA      | ronda       |

Escenari: Doble clic o pestanya desactualitzada
  Atès que dues peticions de mutació comparteixen la mateixa revisió
  Quan el servidor les processa, inclòs si arriben simultàniament
  Aleshores una com a màxim té èxit i l'altra rep 409
  I cada carta, cobrament o resultat s'aplica com a màxim una vegada
```

### GS-09: Sessions i recàrrega (RNF-02, RNF-03, RNF-04)
```gherkin
Escenari: Aïllar i recuperar l'estat
  Atès que A i B són dos clients amb cookies independents
  Quan A inicia una ronda i recarrega la pàgina
  Aleshores A recupera les mateixes cartes visibles i revisió
  I B conserva el seu propi estat inicial
  I cap endpoint permet escollir cartes ni consultar la baralla
```

### GS-10: Saldo i validació (RF-14, RF-15, RF-16)
```gherkin
Escenari: Apostar vàlidament
  Atès que una sessió v2 nova té saldo 1000 i la taula PREPARADA
  Quan el jugador aposta 50 sense que hi hagi naturals
  Aleshores el saldo és 950, l'aposta és 50 i no es pot modificar

Esquema de l'escenari: Rebutjar aposta
  Atès que el saldo és 1000 i la taula està PREPARADA
  Quan arriba una aposta <valor> amb revisió actual
  Aleshores la resposta és 400 amb Aposta invalida
  I saldo, revisió, cartes, comptadors i historial no canvien
  Exemples:
    | valor             |
    | absent            |
    | 0                 |
    | -10               |
    | 9                 |
    | 1001              |
    | 10.5              |
    | text no numeric   |
    | true              |
```
També s'han d'acceptar els límits 10 i 1000, i un enter senar com 11.

### GS-11: Naturals i prioritat (RF-17)
```gherkin
Esquema de l'escenari: Resoldre en repartir
  Atès que les mans inicials són <jugador> i <crupier>
  Quan acaba el repartiment v2
  Aleshores la ronda és RESOLTA amb <resultat> i sense demanar cap carta
  Exemples:
    | jugador | crupier | resultat          |
    | A, K    | A, Q    | empat             |
    | A, K    | 10, 9   | victoria natural  |
    | 10, 9   | A, Q    | derrota           |
```
Una mà 7,7,7 val 21 però no és natural: si guanya, cobra retorn ordinari.
Una sessió v2 amb natural del crupier es resol abans que el jugador pugui
construir un 21 de tres cartes; el comparador de mans també verifica la prioritat.

### GS-12: Liquidació exacta (RF-18)
```gherkin
Esquema de l'escenari: Abonar una sola vegada
  Atès que el saldo abans d'apostar era 1000 i l'aposta és <aposta>
  Quan es resol amb <resultat>
  Aleshores el saldo final és <saldo> i el benefici net és <net>
  I recarregar, consultar l'estat o repetir una petició antiga no torna a pagar
  Exemples:
    | aposta | resultat         | saldo  | net   |
    | 50     | derrota          | 950    | -50   |
    | 50     | empat            | 1000   | 0     |
    | 50     | victoria normal  | 1050   | 50    |
    | 50     | victoria natural | 1075   | 75    |
    | 11     | victoria natural | 1016.5 | 16.5  |
```

### GS-13: Estadístiques i historial (RF-19, RF-20)
```gherkin
Escenari: Conservar els resultats de la sessió
  Atès que una sessió no té rondes i totes les apostes són de 10
  Quan es resolen una victòria ordinària, una derrota, un empat i una victòria natural
  Aleshores jugades és 4, victòries 2, derrotes 1, empats 1 i naturals 1
  I el percentatge és 50,0%, la ratxa és 1 V i el saldo és 1015
  I hi ha 4 entrades d'historial amb tots els camps, ordenades 4, 3, 2, 1
  Quan el jugador prepara una nova ronda
  Aleshores saldo, estadístiques i historial es conserven
```
Comprovar també: comptadors buits i percentatge 0,0%; dues victòries donen
ratxa 2 V; un empat posa la ratxa a 0; dues derrotes donen 2 D; natural
empatat incrementa naturals i empats, sense incrementar victòries.

### GS-14: Saldo insuficient (RF-21)
```gherkin
Escenari: Esgotar fitxes
  Atès que el jugador aposta tot el saldo de 1000
  Quan perd la ronda i prepara la següent
  Aleshores el saldo és 0 i es mostra el missatge de saldo insuficient
  I no pot apostar però pot veure historial i regles i reiniciar
```
Comprovar també el límit amb 9,5 (bloquejat) i 10 (aposta 10 permesa),
usant estat controlat només a les proves.

### GS-15: Reinici confirmat (RF-22, RF-23)
```gherkin
Escenari: Cancel·lar el reinici
  Atès que hi ha saldo modificat, estadístiques i historial
  Quan el jugador prem Reiniciar sessio i cancel·la la confirmació
  Aleshores no s'envia la petició de reinici i es conserva tot

Escenari: Confirmar el reinici
  Atès que la ronda està RESOLTA o la taula PREPARADA
  Quan el jugador confirma el reinici
  Aleshores torna a PREPARADA amb saldo 1000, mans buides i aposta proposada 10
  I estadístiques i historial són buits i la revisió ha augmentat

Escenari: Reinici durant la ronda
  Atès que és TORN_JUGADOR
  Quan s'envia una petició de reinici amb revisió actual
  Aleshores retorna 409 sense modificar cap dada
```

### GS-16: Atalls de teclat (RF-24)
```gherkin
Esquema de l'escenari: Jugar amb teclat
  Atès que és TORN_JUGADOR, sense diàlegs ni focus editable
  Quan es prem <tecla> una vegada
  Aleshores s'executa <accio> amb les validacions del botó corresponent
  Exemples:
    | tecla | accio          |
    | d     | demanar carta  |
    | D     | demanar carta  |
    | p     | plantar-se     |
    | P     | plantar-se     |
```
Verificar que no s'envien peticions amb focus a l'aposta, diàleg de regles
o confirmació obert, estat PREPARADA/RESOLTA, espera HTTP o tecla repetida.

### GS-17: Interfície adaptable i accessible (RNF-05, RNF-06)
```gherkin
Esquema de l'escenari: Mostrar i operar la taula
  Atès que el viewport és <mida>
  Quan el jugador juga una ronda amb botons i consulta el resultat
  Aleshores les cartes són llegibles, sense solapaments ni scroll horitzontal
  I pot arribar als controls amb Tab i veu el focus
  I el resum textual no revela la carta oculta i anuncia el resultat
  Exemples:
    | mida     |
    | 1280x720 |
    | 390x844  |
```

### GS-18: Contracte HTTP i límits (RF-13, RNF-07)
```gherkin
Escenari: Rebutjar format incorrecte
  Atès que existeix una sessió amb revisió coneguda
  Quan arriba un POST amb JSON malformat o sense revisió entera
  Aleshores retorna 400 amb Peticio invalida i cap dada canvia

Escenari: Arribar a 21 després de demanar
  Atès que el jugador té 10 i 5 i la següent carta és 6
  Quan demana carta
  Aleshores s'executa el torn del crupier i la ronda queda RESOLTA
  I en v2 el 21 de tres cartes no rep pagament de natural

Escenari: 21 inicial a v1
  Atès que el jugador rep A i K a v1
  Aleshores segueix TORN_JUGADOR, pot plantar-se i no pot demanar carta
  Quan intenta demanar via API
  Aleshores rep 409 i no canvia cap dada
```

### GS-19: Compondre i esborrar l'aposta (RF-25, RF-26)
```gherkin
Escenari: Editar sense cobrar abans de repartir
  Atès que el saldo és 1000 i la taula està PREPARADA
  Quan el jugador esborra l'aposta i prem dues vegades la fitxa de 25
  Aleshores l'aposta proposada és 50 i el saldo actual continua sent 1000
  I el saldo previst després d'apostar mostra 950
  Quan el jugador esborra l'aposta
  Aleshores la proposta és 0 i el saldo actual continua sent 1000
  I repartir està deshabilitat fins que hi hagi una aposta vàlida

Escenari: No excedir el saldo amb una fitxa
  Atès que el saldo actual és 30 i la proposta és 25
  Quan el jugador prem la fitxa de 10
  Aleshores la proposta continua sent 25 i es mostra Aposta superior al saldo disponible
  I no s'ha enviat cap mutació al servidor
```
Comprovar també la fitxa de 50, el camp numèric amb aposta 11 i que els
controls d'edició estan deshabilitats fora de PREPARADA. La validació del
servidor GS-10 s'aplica igualment si es manipula el navegador.

### GS-20: Indicadors de sessió i baralla (RF-27)
```gherkin
Escenari: Mostrar els imports i cartes correctes
  Atès que una sessió v2 nova està PREPARADA
  Aleshores mostra saldo inicial 1000, actual 1000 i balanç 0
  I mostra Baralla: pendent de repartir i aposta activa 0
  Quan reparteix amb aposta 50 sense naturals
  Aleshores mostra saldo actual 950, balanç -50, aposta activa 50 i baralla 48/52
  Quan guanya la ronda amb un únic robatori addicional
  Aleshores mostra saldo actual 1050, balanç 50 i baralla 47/52
  Quan prepara Nova ronda
  Aleshores conserva els imports de sessió i mostra aposta activa 0 i baralla pendent
```

## 10. Traçabilitat i adaptació d'escenaris

| Requisits | Històries o necessitat | Escenaris |
|---|---|---|
| RF-01 | US-01 | GS-01 |
| RF-02, RF-04 | US-01, US-03 | GS-02, GS-07 |
| RF-03 | US-02, US-03 | GS-03 |
| RF-05, RF-06 | US-02 | GS-04 |
| RF-07, RF-08 | US-02 | GS-05, GS-18 |
| RF-09, RF-10 | US-03 | GS-06 |
| RF-11, RF-12 | US-01, US-04 | GS-07 |
| RF-13 | Accions coherents | GS-08, GS-15, GS-18 |
| RF-14, RF-15, RF-16 | US-05 | GS-10 |
| RF-17 | US-06 | GS-11, GS-18 |
| RF-18 | US-05, US-06 | GS-12 |
| RF-19, RF-20 | US-07 | GS-13 |
| RF-21 | US-05 | GS-14 |
| RF-22, RF-23 | US-08 | GS-15 |
| RF-24 | US-09 | GS-16 |
| RF-25, RF-26 | US-05 | GS-19 |
| RF-27 | US-03, US-05, US-07 | GS-20 |
| RNF-01, RNF-06 | Stack i accés | GS-01, GS-17 |
| RNF-02 | Informació oculta | GS-02, GS-09, GS-17 |
| RNF-03, RNF-04 | Aïllament i verificació | GS-09 i baralles controlades de GS-02 a GS-15 |
| RNF-05 | Adaptació de pantalla | GS-17 |
| RNF-07 | Concurrència i peticions obsoletes | GS-08, GS-12, GS-18 |

En v2, tots els inicis vàlids de GS-02 a GS-09 i GS-18 afegeixen aposta 10.
El cas de 21 inicial a v1 de GS-18 es conserva com a prova històrica de v1;
a v2 el substitueixen els casos GS-11. Els altres escenaris de v1 continuen
vigents amb dades sense naturals inicials. Les proves de repartiment han de
comprovar tots els pals/valors i la reutilització d'una baralla nova, sense
afirmar que dues barreges aleatòries hagin de ser sempre diferents.

## 11. Increment 3 - taula amb jugadors bot (v3.0)

Aquest increment conserva v2.0 amb 0 bots i amplia regles quan hi ha bots.
Els escenaris GS-01 a GS-20 continuen vigents amb les adaptacions de versió
ja documentades a la secció 10 i configuració de 0 bots. El contracte s'amplia
amb el camp `bots`; comparar el JSON complet exigeix admetre aquest camp nou.
Amb bots s'amplien explícitament RF-02/RF-15 (repartiment), RF-06/RF-07/RF-17
(continuació per altres mans), RF-20 (punts finals de taula a l'historial)
i RF-23 (reinici amb seients). Les decisions són a 2.2 i els models a 4.5/4.6.

### 11.1 Requisits de l'increment 3

- **RF-28:** Mentre la taula sigui `PREPARADA`, el sistema Blackjack ha de
  proveir al jugador la capacitat de fixar el nombre de seients de bot actius
  en 0, 1 o 2; fora de `PREPARADA` ha de rebutjar la petició aplicant RF-13.
- **RF-29:** Si el nombre de bots rebut no és un enter de 0 a 2, el sistema
  Blackjack ha de retornar HTTP 400 i `Configuracio de bots invalida`, sense
  modificar seients, saldos, cartes ni revisió.
- **RF-30:** En activar un seient per primera vegada, el sistema Blackjack
  ha d'assignar-li la personalitat fixa de 2.2 i saldo propi de 1000 fitxes;
  en desactivar-lo o reactivar-lo, ha de conservar saldo, comptadors i retirada,
  sense alterar les dades del jugador ni recarregar fitxes.
- **RF-31:** Quan el jugador iniciï una ronda amb seients actius, el sistema
  Blackjack ha de descomptar a cada bot no retirat la seva aposta fixa i
  repartir dues cartes visibles a cada participant en l'ordre de la secció 2.2.
  Aquest requisit amplia RF-02 i RF-15 sense modificar-los per a 0 bots.
- **RF-32:** Si en iniciar una ronda el saldo d'un bot és inferior a la seva
  aposta fixa, el sistema Blackjack ha de marcar-lo com a `RETIRAT`, no
  repartir-li cartes ni cobrar-li res, i continuar la ronda amb la resta.
- **RF-33:** Quan acabi el torn del jugador, el sistema Blackjack ha de
  resoldre el torn de cada bot participant sense natural per ordre de seient
  aplicant les guardes
  de personalitat de la secció 2.2 i l'ajust d'asos de RF-03, dins de la
  mateixa petició; si l'humà té natural i el crupier no, ha d'executar-los
  dins del mateix inici de ronda, sense esperar una acció humana impossible.
- **RF-34:** Si el crupier no té natural, el sistema Blackjack ha d'executar
  el seu torn només quan quedi almenys una mà pendent de comparació després
  dels torns dels participants; en qualsevol altre cas, ha de revelar sense
  robar. Aquest requisit amplia RF-06, RF-07 i RF-17 segons 2.2.
- **RF-35:** En resoldre una ronda, el sistema Blackjack ha de liquidar la mà
  de cada bot una única vegada amb el retorn brut de la secció 2 i actualitzar
  només els comptadors d'aquell seient. La ronda ha de liquidar també la mà
  humana una vegada segons el seu propi resultat, sense transferir guanys
  ni pèrdues dels bots al jugador. La liquidació global és atòmica.
- **RF-36:** El sistema Blackjack ha de mostrar cada seient actiu amb el seu
  nom, la seva personalitat, les seves cartes, els seus punts, la seva aposta
  fixa, el seu saldo i el seu resultat o la indicació de retirat, complint
  RNF-05 i RNF-06 als dos viewports.
- **RF-37:** Quan el jugador confirmi el reinici, el sistema Blackjack ha de
  restablir també el saldo, els comptadors i l'estat de retirada de cada
  bot ja creat, inclosos els desactivats, conservant el nombre de seients
  configurat i incrementant la revisió una vegada per tot el reinici.
- **RF-38:** Mentre hi hagi seients actius, el panell `Regles` de RF-12 ha de
  descriure les guardes de cada personalitat, l'ordre de torns i la
  independència dels saldos dels bots respecte del saldo del jugador.

### 11.2 Ampliació del contracte web

| Mètode i ruta | Funció | Increment |
|---|---|---|
| POST /api/taula | Fixar el nombre de seients de bot actius | 3 |

`POST /api/taula` segueix l'ordre de validació de la secció 8: JSON i revisió
vàlids (400), revisió actual i estat `PREPARADA` (409) i, finalment, `bots`
enter de 0 a 2 (400). Un booleà o un decimal no són valors vàlids. Com qualsevol
mutació correcta, incrementa la revisió una vegada.
Amb el mateix nombre de bots es retorna èxit i s'incrementa revisió, però
no s'alteren les dades dels seients. Sense sessió inicialitzada es retorna
409, com a la resta de POST; cal començar per GET /api/estat.

En v3 la vista pública afegeix `bots`, una llista ordenada per seient amb
`seient`, `nom`, `personalitat`, `estat`, `cartes`, `punts`, `aposta_meitats`,
`saldo_meitats`, `resultat` i `comptadors`. `seient` és 1 o 2, `nom` és
`Bot 1` o `Bot 2`, i `personalitat` és `PRUDENT` o `AGRESSIU` respectivament.
`comptadors` conté `jugades`, `victories`, `derrotes` i `empats`, enters no negatius.
Amb 0 bots la llista és buida i els altres camps mantenen el comportament v2;
el JSON no és literalment idèntic, perquè afegeix `bots`.
L'estat d'un seient és `ESPERANT`, `EN_JOC`,
`PLANTAT`, `PASSAT`, `RESOLT` o `RETIRAT`; `resultat` és null mentre la ronda
no estigui resolta. Els imports continuen sent enters en mitges fitxes amb
sufix `_meitats`. El servidor no accepta cap dada de bot enviada pel navegador
com a autoritat: el navegador només pot fixar quants seients hi ha actius.

A PREPARADA cada bot habilitat mostra `ESPERANT` o `RETIRAT`, cartes buides,
punts 0, `aposta_meitats` 0 i `resultat` null. Durant TORN_JUGADOR, els bots
participants mostren `EN_JOC` o `PLANTAT` si tenen natural; cap natural es paga
encara. A RESOLTA, mostren `RESOLT` amb cartes i resultat finals. `PASSAT` és
un estat intern del torn automàtic que no requereix una resposta intermèdia.
Un retirat sempre mostra mà buida, punts 0, aposta 0 i resultat null; el seu
saldo i comptadors es conserven. Els desactivats no apareixen a la llista.
`aposta_meitats` és l'aposta cobrada de la ronda, no la fixa de la personalitat;
la UI pot etiquetar l'aposta fixa de 10/50 segons 2.2 fins i tot si no participa.
`resultat` té el mateix format de tipus/motiu que el del jugador.

Configurar bots i tots els seus efectes són una única mutació. Igualment,
un POST que resol jugador, bots i crupier incrementa la revisió una sola vegada,
no per cada carta o seient; dues peticions simultànies amb revisió antiga es
rebutgen sense cobraments parcials. RNF-03 aïlla també els bots entre sessions.
La resposta inicial només és TORN_JUGADOR si l'humà té una decisió pendent;
si ell o el crupier té natural, l'automatisme completa la ronda i retorna RESOLTA.

### 11.3 Criteris d'acceptació Gherkin

#### GS-21: Configurar els seients de la taula (RF-28, RF-29, RF-30)
```gherkin
Escenari: Activar dos bots
  Atès que una sessió v3 nova està PREPARADA amb 0 bots
  Quan el jugador fixa 2 bots amb revisió actual
  Aleshores el seient 1 és PRUDENT i el seient 2 és AGRESSIU
  I cada bot té saldo 1000, comptadors a zero i estat ESPERANT
  I el saldo i les estadístiques del jugador no canvien

Esquema de l'escenari: Rebutjar configuracions invàlides
  Atès que la taula està PREPARADA
  Quan arriba una configuració de bots <valor> amb revisió actual
  Aleshores la resposta és 400 amb Configuracio de bots invalida i cap dada canvia
  Exemples:
    | valor           |
    | absent          |
    | -1              |
    | 3               |
    | 1.5             |
    | 1.0             |
    | true            |
    | text no numeric |
    | null            |
    | llista buida    |

Esquema de l'escenari: Configurar fora de PREPARADA
  Atès que l'estat és <estat>
  Quan s'envia una configuració de 2 bots amb revisió actual
  Aleshores la resposta és 409 amb Accio no permesa i els seients no canvien
  Exemples:
    | estat        |
    | TORN_JUGADOR |
    | RESOLTA      |
```

#### GS-22: Repartiment amb bots i informació visible (RF-31, RNF-02)
```gherkin
Escenari: Repartir amb dos bots actius
  Atès que la taula té 2 bots i el jugador aposta 10
  I la baralla controlada comença per 10, 9, 4, 8, 7, 2, 6, K
  Quan el jugador inicia la ronda
  Aleshores el jugador té 10 i 7 amb 17 punts
  I el seient 1 té 9 i 2 amb 11 punts i el seient 2 té 4 i 6 amb 10 punts
  I es veu el 8 del crupier, 8 punts visibles i una carta oculta
  I la resposta no conté el valor K, el seu pal ni el total real del crupier
  I queden 44 cartes al servidor i l'estat és TORN_JUGADOR
  I el saldo del jugador és 990, el del seient 1 és 990 i el del seient 2 és 950
```

#### GS-23: Guardes de personalitat (RF-33)
```gherkin
Esquema de l'escenari: Resoldre el torn d'un bot
  Atès que el bot <personalitat> té <ma> i la carta visible del crupier és <visible>
  I les cartes següents de la baralla són <seguents>
  Quan el jugador tanca el seu torn
  Aleshores el bot acaba amb <punts> punts i ha demanat <nombre> cartes
  Exemples:
    | personalitat | ma    | visible | seguents | punts | nombre |
    | PRUDENT      | 9, 5  | 10      | 3        | 17    | 1      |
    | PRUDENT      | 10, 5 | 6       | 2        | 15    | 0      |
    | PRUDENT      | A, 5  | 10      | 2        | 18    | 1      |
    | PRUDENT      | A, 6  | 10      | K        | 17    | 1      |
    | PRUDENT      | A, 7  | 10      | 2        | 18    | 0      |
    | AGRESSIU     | 10, 7 | 9       | 2        | 19    | 1      |
    | AGRESSIU     | 10, 7 | 5       | 2        | 17    | 0      |
    | AGRESSIU     | A, 7  | 5       | 2        | 20    | 1      |
    | AGRESSIU     | A, 8  | 5       | 2        | 19    | 0      |
    | AGRESSIU     | 10, 8 | A       | K        | 28    | 1      |
    | AGRESSIU     | 10, 8 | 6       | 2        | 18    | 0      |
    | AGRESSIU     | 10, 8 | 7       | A        | 19    | 1      |
    | AGRESSIU     | 10, 9 | 10      | 2        | 19    | 0      |
    | PRUDENT      | A, K  | 9       | 2        | 21    | 0      |
```
Cada fila aïlla la mà del bot que es prova; no s'han d'introduir robatoris
d'un seient anterior a la seva baralla de prova. Es comproven límits de mà
suau/dura, transició de suau a dura, visibles 6/7/as i natural. Cap bot demana
amb 21 punts o més. A les proves de taula s'afegeix un cas amb dos bots que
demanen, per comprovar que el seient 2 rep les cartes restants després de l'1.

#### GS-24: El crupier juga si queda una mà pendent de comparació (RF-34)
```gherkin
Escenari: El jugador es passa amb un bot encara a la taula
  Atès que hi ha 1 bot PRUDENT, aposta humana 10 i saldos inicials 1000
  I la baralla comença per 10, 10, 9, 8, 8, 7, K, 2
  Quan el jugador demana carta i rep una K
  Aleshores el jugador perd amb 28 punts i no rep més cartes
  I el bot resol el seu torn i es planta amb 18 punts
  I el crupier demana el 2 i acaba amb 18 perquè queda una mà pendent de comparació
  I el jugador queda amb saldo 990 i el bot empata amb saldo 1000
  I l'historial humà registra derrota, 28 punts propis i 18 del crupier

Escenari: Tots els participants s'han passat
  Atès que hi ha 1 bot actiu, el jugador s'ha passat i el bot també
  Quan es resol la ronda
  Aleshores el crupier revela la seva mà sense demanar cap carta
  I tots dos perden la seva aposta

Esquema de l'escenari: Decidir el torn del crupier després dels participants
  Atès que no hi ha naturals i els punts finals són <huma> i <bot>
  I el crupier té 16 i la següent carta és 2
  Quan s'avalua si ha de jugar el crupier
  Aleshores demana <robatoris> cartes
  Exemples:
    | huma | bot | robatoris |
    | 18   | 18  | 1         |
    | 28   | 18  | 1         |
    | 18   | 24  | 1         |
    | 28   | 24  | 0         |
```

#### GS-25: Liquidació i retirada dels bots (RF-32, RF-35)
```gherkin
Esquema de l'escenari: Liquidar cada bot una sola vegada
  Atès que el bot <personalitat> té saldo 1000 i aposta fixa <aposta>
  Quan la ronda es resol amb <resultat> per a aquest bot
  Aleshores el seu saldo final és <saldo> i els seus comptadors sumen una jugada
  I la mà humana es liquida només segons el seu resultat, sense imports del bot
  I repetir una petició antiga o recarregar no torna a pagar-lo
  Exemples:
    | personalitat | aposta | resultat         | saldo |
    | PRUDENT      | 10     | derrota          | 990   |
    | PRUDENT      | 10     | empat            | 1000  |
    | AGRESSIU     | 50     | victoria normal  | 1050  |
    | AGRESSIU     | 50     | victoria natural | 1075  |

Escenari: Bot sense saldo suficient
  Atès que el bot AGRESSIU té saldo 30 i aposta fixa 50
  Quan el jugador inicia una ronda
  Aleshores el bot queda RETIRAT, no rep cartes i el seu saldo continua sent 30
  I la ronda es reparteix i es juga amb la resta de participants
  Quan el jugador confirma el reinici de la sessió
  Aleshores el bot torna a saldo 1000, estat ESPERANT i comptadors a zero
```
Provar també els límits: PRUDENT amb 10 i AGRESSIU amb 50 sí juguen; PRUDENT
amb 9,5 i AGRESSIU amb 49,5 no. Un retirat no incrementa jugades ni consumeix
cartes: amb dos seients habilitats i només un participant es reparteixen 6
cartes; amb tots dos retirats, 4 i es conserven els resultats v2.

#### GS-26: Presentació dels seients (RF-36, RF-38)
```gherkin
Esquema de l'escenari: Mostrar la taula amb bots
  Atès que el viewport és <mida> i hi ha 2 bots actius
  Quan el jugador juga una ronda completa
  Aleshores cada seient mostra nom, personalitat, cartes, punts, aposta fixa i saldo
  I les cartes són llegibles sense solapaments ni scroll horitzontal
  I el resum textual inclou els seients sense revelar la carta oculta
  Exemples:
    | mida     |
    | 1280x720 |
    | 390x844  |

Escenari: Regles amb bots actius
  Atès que hi ha seients actius
  Quan el jugador obre Regles
  Aleshores el panell descriu les guardes de cada personalitat i l'ordre de torns
  I indica que els saldos dels bots són independents del seu
  I l'estat del servidor no canvia
```

#### GS-27: Compatibilitat amb la taula sense bots (RF-28, RF-34)
```gherkin
Escenari: Regressió amb 0 bots
  Atès que una sessió v3 té 0 bots actius
  Quan s'executen els escenaris GS-02, GS-04, GS-06, GS-11 i GS-12
  Aleshores els resultats, els saldos i el nombre de cartes restants són els de v2
  I la vista pública conté una llista de bots buida
  I el crupier no demana cartes quan el jugador es passa
```

#### GS-28: Naturals i continuació automàtica de la taula (RF-33, RF-34, RF-35)
```gherkin
Escenari: Natural humà sense bloquejar els bots
  Atès que hi ha 1 bot PRUDENT, aposta humana 10 i saldos 1000
  I la baralla comença per A, 10, 9, K, 5, 7, 2
  Quan s'inicia la ronda
  Aleshores la mateixa petició retorna RESOLTA sense esperar plantar-se
  I l'humà té natural, el bot es planta amb 15 i el crupier acaba amb 18
  I el saldo humà és 1015 i el del bot és 990
  I l'historial i els comptadors registren una sola ronda

Escenari: Tots els participants amb natural
  Atès que hi ha 1 bot PRUDENT, aposta humana 10 i saldos 1000
  I la baralla comença per A, A, 9, K, Q, 7
  Quan s'inicia la ronda
  Aleshores retorna RESOLTA amb saldo humà 1015 i saldo del bot 1015
  I el crupier revela 16 punts sense robar cap carta

Escenari: Natural exclusiu del bot
  Atès que hi ha 1 bot PRUDENT i la baralla comença per 10, A, 9, 8, K, 7, 2
  Quan s'inicia la ronda amb aposta 10
  Aleshores continua TORN_JUGADOR i el natural del bot encara no està pagat
  Quan el jugador es planta amb 18
  Aleshores el bot no demana, el crupier arriba a 18 i es resol la taula
  I l'humà empata amb saldo 1000 i el bot guanya amb saldo 1015

Escenari: Natural del crupier amb un bot natural
  Atès que hi ha 1 bot PRUDENT i la baralla comença per 10, A, A, 8, K, Q
  Quan s'inicia la ronda amb aposta 10
  Aleshores retorna RESOLTA sense torns addicionals
  I el jugador perd amb saldo 990 i el bot empata amb saldo 1000
```
Totes les cartes d'un mateix valor utilitzen pals diferents. Provar també
humà passat amb bot natural: es revela el crupier sense robar perquè cap mà
necessita comparació. Amb dos bots, un natural no impedeix que l'altre jugui.

#### GS-29: Configuració persistent i reinici (RF-28, RF-30, RF-37)
```gherkin
Escenari: Desactivar no recarrega fitxes
  Atès que la taula està PREPARADA amb 2 bots ja creats
  I PRUDENT té 980 i AGRESSIU té 30 i estat RETIRAT, amb comptadors coneguts
  Quan es configura 0 bots i després es configuren 2
  Aleshores recuperen els mateixos saldos, comptadors i retirada
  I repetir la configuració 2 tampoc els restableix

Escenari: Reiniciar també els seients amagats
  Atès que s'han creat dos bots amb dades modificades i ara només hi ha 1 habilitat
  Quan el jugador confirma el reinici
  Aleshores es conserva 1 bot habilitat i tots dos saldos guardats tornen a 1000
  I tots els comptadors i retirades es restableixen, i la revisió augmenta una vegada
  Quan el jugador torna a habilitar 2 bots
  Aleshores el segon té també saldo 1000 i comptadors a zero
```
Cancel·lar la confirmació conserva tant dades visibles com amagades. Una
recàrrega recupera configuració i saldos; un altre client continua amb 0 bots.

#### GS-30: Mutacions atòmiques amb bots (RF-29, RF-31, RF-35, RNF-03, RNF-07)
```gherkin
Escenari: Doble petició de tancament
  Atès que hi ha 2 bots i és TORN_JUGADOR
  Quan dues peticions de plantar-se arriben amb la mateixa revisió
  Aleshores només una resol la taula i l'altra retorna 409
  I cada participant cobra i incrementa jugades una sola vegada
  I hi ha una entrada nova a l'historial humà i una sola revisió addicional

Escenari: Configuració obsoleta
  Atès que dues peticions de configuració porten la mateixa revisió actual
  Quan es processen totes dues
  Aleshores només una configura seients i l'altra retorna 409 sense cap canvi

Escenari: Aposta humana invàlida no cobra bots
  Atès que hi ha 2 bots amb saldos i comptadors coneguts
  Quan s'intenta iniciar amb una aposta humana invàlida i revisió actual
  Aleshores retorna 400 i no canvien cartes, seients, saldos, comptadors ni revisió
```
Verificar també l'ordre d'errors: JSON o revisió de tipus incorrecte dona 400
abans de validar `bots`; revisió obsoleta dona 409 abans d'un nombre invàlid.
Dos clients amb cookies independents no comparteixen ni configuració ni saldos.

### 11.4 Traçabilitat de l'increment 3

| Requisits | Històries o necessitat | Escenaris |
|---|---|---|
| RF-28, RF-29, RF-30 | US-10 | GS-21, GS-27, GS-29, GS-30 |
| RF-31 | US-10 | GS-22, GS-30 |
| RF-32 | US-12 | GS-25 |
| RF-33 | US-11 | GS-23, GS-28 |
| RF-34 | US-10, US-11 | GS-24, GS-27, GS-28 |
| RF-35 | US-12 | GS-25, GS-28, GS-30 |
| RF-36 | US-12 | GS-26 |
| RF-37 | US-12 | GS-25, GS-29 |
| RF-38 | US-11 | GS-26 |
| RNF-02, RNF-03, RNF-07 | Informació oculta, aïllament i concurrència amb bots | GS-22, GS-25, GS-29, GS-30 |
| RNF-05, RNF-06 | Adaptació i accés amb seients | GS-26 |

Els escenaris GS-21 a GS-30 no substitueixen cap escenari anterior. Les proves
de v3 han d'incloure la regressió de GS-27 abans de donar l'increment per tancat.
