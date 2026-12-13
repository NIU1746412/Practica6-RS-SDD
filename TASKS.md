# TASKS.md - Blackjack

## Seguiment

`[ ]` pendent, `[/]` en curs, `[x]` finalitzada i verificada.
Implementar una tasca per torn. No marcar-la completada només per generar
codi: registrar comandes executades, resultat i comprovacions manuals.
Els escenaris Gherkin són criteris; no són proves executables automàticament
fins que es tradueixin a pytest. Les proves de navegador s'indiquen com a manuals.

Base documental inicial preparada amb Codex. Progres vigent a la checklist.
Continuacio amb Codex autoritzada per l'equip en esgotar el pla gratuit d'OpenCode.

## Increment 1 - v1.0, ronda bàsica

- [x] **1.1 - Esquelet Flask i taula inicial.** Crear `src/__init__.py`,
  `src/app.py` amb fàbrica `create_app`, plantilla amb Canvas i controls HTML,
  i `test/conftest.py`. Crear prova GET / i GET /api/estat inicial.
  Requisits: RF-01, RNF-01, RNF-06. Escenari: GS-01. Dependències: cap.
  Verificació: pytest de pàgina i estat; arrencada al port 5000.

- [x] **1.2 - Cartes, baralla i puntuació.** Crear motor independent de Flask
  a `src/joc.py`; provar les 52 cartes úniques, extracció sense repeticions,
  baralla controlada injectable i ajust de múltiples asos.
  Requisits: RF-02 (baralla), RF-03, RNF-04. Escenaris: GS-02 (baralla), GS-03.
  Dependència: 1.1. Verificació: pytest unitari del motor.

- [x] **1.3 - Sessions i vista pública.** Implementar magatzem en memòria,
  identificador opac, cookie, aïllament i serialització sense cartes ocultes.
  Incloure `cartes_restants` sense enviar identitats ni ordre de cartes.
  Preparar bloqueig per sessió i revisió d'estat; provar recuperació després
  de recarregar i absència d'endpoint de cartes controlades.
  Requisits: RNF-02, RNF-03, RNF-04, RNF-07 (infraestructura).
  Escenaris: GS-09, GS-02 (vista). Dependència: 1.2.
  Verificació: pytest amb dos clients independents i inspecció del JSON.

- [x] **1.4 - Iniciar ronda i validar peticions.** Implementar POST /api/ronda,
  ordre de repartiment, ocultació, validació JSON/revisió/estat i rebuig de
  peticions obsoletes. No implementar apostes encara.
  Requisits: RF-02, RF-04, RF-13, RNF-02, RNF-07.
  Escenaris: GS-02, GS-08 (iniciar), GS-18 (format).
  Dependència: 1.3. Verificació: pytest d'èxit, errors sense canvis i doble inici.

- [x] **1.5 - Torn automàtic i comparador.** Implementar al motor crupier
  fins a 17, 17 suau, excés, comparació i resultat únic, encara sense naturals.
  Requisits: RF-06 (resolució), RF-08, RF-09, RF-10.
  Escenaris: GS-05, GS-06. Dependència: 1.4.
  Verificació: pytest del motor amb baralles deterministes i totes les branques.

- [x] **1.6 - Accions del jugador i nova ronda.** Implementar POST /api/demanar,
  /api/plantar i /api/nova-ronda, transicions, revelació i controls de revisió.
  Provar 21 després de demanar, excés sense torn del crupier i 21 inicial v1.
  Requisits: RF-05, RF-06, RF-07, RF-10, RF-11, RF-13, RNF-07.
  Escenaris: GS-04 a GS-08, GS-18.
  Dependència: 1.5. Verificació: pytest HTTP i peticions simultànies/obsoletes.

- [x] **1.7 - Dibuix de joc Canvas.** Crear mòdul de dibuix a
  `src/static/render.js` i estil bàsic: mans, revers, punts i resultat a
  partir de la vista pública, sense calcular regles ni accedir a cartes ocultes.
  Requisits: RF-01, RF-04, RF-10, RNF-01, RNF-02.
  Escenaris: GS-01, GS-02, GS-06. Dependència: 1.6.
  Verificació: pytest existent i inspecció manual amb estats controlats de proves.

- [x] **1.7b - Transport HTTP i controls.** Crear `src/static/api.js` i
  `src/static/joc.js`: carregar estat, enviar revisió, connectar botons,
  bloquejar peticions en curs i mostrar errors HTTP o de xarxa sense inventar
  un resultat local. Davant una resposta perduda, consultar estat per recuperar-se.
  Requisits: RF-05, RF-07, RF-11, RF-13, RNF-07.
  Escenaris: GS-04 a GS-08. Dependència: 1.7.
  Verificació: pytest existent i joc manual, doble clic i simulació de fallada de xarxa.

- [x] **1.7c - Adaptació i accés textual.** Adaptar Canvas i disposició als
  dos viewports; afegir resum textual, aria-live, etiquetes i focus visible.
  Requisits: RNF-05, RNF-06. Escenari: GS-17. Dependència: 1.7b.
  Verificació: comprovació manual de mides, focus i absència de filtració textual.

- [x] **1.8 - Regles consultables.** Crear panell de regles v1 amb obrir/tancar,
  focus accessible i sense mutació del joc. Reflectir baralla, asos i crupier.
  Requisits: RF-12, RNF-06. Escenaris: GS-07 (regles), GS-17.
  Dependència: 1.7c. Verificació: prova de contingut i comprovació manual de l'estat.

- [x] **1.9 - Validació de v1.0.** Executar `python -m pytest test -q`, jugar
  rondes completes, verificar models Mermaid respecte del motor i registrar
  els resultats. Confirmar que no s'han afegit funcions de v2 anticipadament.
  Requisits: RF-01 a RF-13, RNF-01 a RNF-07 aplicables.
  Escenaris: GS-01 a GS-09, GS-17 i GS-18 en v1.
  Dependència: 1.8. Verificació: suite completa i revisió manual.

## Increment 2 - v2.0, saldo i ampliacions

Abans de començar, revisar en equip les seccions 2 i 6 de SPECIFICATIONS.md
i registrar al Git qualsevol canvi acordat. Adaptar els inicis de v1 amb aposta
vàlida i conservar al Git l'especificació de la primera versió.

- [x] **2.1 - Saldo i aposta validada.** Ampliar estat amb imports en mitges
  fitxes, saldo inicial, aposta i validació. Adaptar proves d'inici v1 amb 10.
  Descomptar una vegada, impedir canvis actius i provar límits/booleans/absència.
  Requisits: RF-14, RF-15, RF-16, RNF-07.
  Escenaris: GS-10, GS-08 (cobrament únic). Dependència: 1.9.
  Verificació: pytest; errors conserven tota la sessió i la revisió.

- [x] **2.2 - Naturals i liquidació exacta.** Detectar naturals inicials,
  prioritzar-los i liquidar cada resultat una vegada. Provar aposta senar 11,
  dos naturals i 21 no natural; actualitzar el cas històric v1 de GS-18.
  Requisits: RF-17, RF-18, RNF-07.
  Escenaris: GS-11, GS-12, GS-18. Dependència: 2.1.
  Verificació: pytest motor/HTTP i repetició de peticions de tancament.

- [x] **2.3 - Estadístiques.** Actualitzar comptadors, naturals, percentatge i
  ratxa exclusivament en resoldre. Inicialitzar a zero i conservar en nova ronda.
  Requisits: RF-14 (comptadors), RF-19.
  Escenari: GS-13 (estadístiques). Dependència: 2.2.
  Verificació: pytest de seqüències, empats i natural empatat.

- [x] **2.4 - Historial de sessió.** Registrar un resultat complet per ronda,
  ordenar més recent primer i conservar-lo en nova ronda/recàrrega.
  Requisit: RF-20. Escenaris: GS-13 (historial), GS-12 (unicitat).
  Dependència: 2.3. Verificació: pytest de camps, ordre, saldo i no duplicació.

- [x] **2.5 - Reinici i saldo insuficient al servidor.** Implementar
  /api/reiniciar, revisió creixent i bloqueig en ronda activa; provar saldo
  insuficient i imports límit sense alterar els resultats anteriors.
  Requisits: RF-21, RF-23, RF-13.
  Escenaris: GS-14, GS-15 (API). Dependència: 2.4.
  Verificació: pytest; petició anterior al reinici continua sent obsoleta.

- [x] **2.6 - Interfície d'aposta i saldo.** Incorporar camp numèric,
  fitxes +10/+25/+50, Esborrar aposta, saldo actual/previst, resultat net i
  indicadors RF-27 a partir de la vista pública existent. Mostrar
  mitges fitxes exactes i bloquejar repartiment amb proposta invàlida.
  Requisits: RF-14 a RF-18 (presentació), RF-21, RF-25, RF-26, RF-27.
  Escenaris: GS-10 a GS-12, GS-14, GS-19, GS-20. Dependència: 2.5.
  Verificació: pytest de vista pública i comprovació manual d'aposta/indicadors.

- [x] **2.6b - Panells d'estadístiques i historial.** Mostrar comptadors,
  percentatge, ratxa, historial complet i balanç, conservats en nova ronda.
  Requisits: RF-19, RF-20, RF-27 (presentació), RNF-05, RNF-06.
  Escenaris: GS-13, GS-17, GS-20. Dependència: 2.6.
  Verificació: pytest existent i comprovació manual amb historial llarg i dos viewports.

- [x] **2.6c - Confirmació de reinici i regles v2.** Connectar Reiniciar,
  confirmar/cancel·lar, gestionar focus i bloqueig en ronda activa; actualitzar
  Regles amb naturals, retorn brut, benefici net i apostes.
  Requisits: RF-12, RF-22, RF-23, RNF-06.
  Escenaris: GS-07 (regles), GS-15, GS-17. Dependència: 2.6b.
  Verificació: pytest existent i comprovació manual de confirmar, cancel·lar i focus.

- [x] **2.7 - Atalls D/P.** Connectar teclat als mateixos gestors que els
  botons; ignorar repetides, focus editable, diàlegs, fora de torn i espera HTTP.
  Mostrar els atalls a controls/regles.
  Requisit: RF-24. Escenari: GS-16. Dependència: 2.6c.
  Verificació: checklist manual de tots els casos GS-16 i regressió pytest.

- [x] **2.8 - Validació de v2.0.** Executar suite completa, verificar
  liquidació/ocultació/sessions i jugar sessions amb naturals, empats,
  esgotament de saldo i reinici. Comparar motor amb els models Mermaid.
  Requisits: RF-01 a RF-27 i RNF-01 a RNF-07, amb les ampliacions vigents.
  Escenaris: GS-01 a GS-20 amb les adaptacions documentades.
  Dependència: 2.7. Verificació: pytest i checklist manual final registrada.

## Increment 3 - v3.0, taula amb jugadors bot

Abans de començar, revisar en equip la secció 2.2, els models 4.5 i 4.6 i la
secció 11 de SPECIFICATIONS.md, i registrar al Git qualsevol canvi acordat.
Amb 0 bots actius el comportament ha de continuar sent el de v2.0, amb les
adaptacions de versió de la secció 10. El JSON afegeix `bots: []`: les proves
de resposta completa s'han d'adaptar a aquest camp, sense canviar resultats,
saldos, cartes ni les regles anteriors.

- [x] **3.1 - Personalitats i guardes al motor.** Afegir a `src/joc.py` les
  personalitats PRUDENT i AGRESSIU amb aposta fixa i decisió demanar/plantar-se
  a partir dels punts, la suavitat de la mà i la carta visible del crupier;
  no rebre carta oculta, ordre de baralla ni dades dels altres jugadors.
  Funció pura, sense Flask ni sessió. Requisits: RF-30, RF-33.
  Escenari: GS-23. Dependència: 2.8.
  Verificació: pytest unitari de la primera decisió de cada fila de GS-23 i
  els límits 15, 17, 18, 19 i 21; el bucle complet es verifica a 3.3.

- [x] **3.2 - Seients, saldos i retirada.** Ampliar l'estat de sessió amb la
  seients, personalitat, saldo propi en mitges fitxes, comptadors i estat
  ESPERANT/RETIRAT. Preservar dades en desactivar/reactivar; comprovar retirada
  a l'inici de ronda, sense cobrar ni comptar al retirat. Implementar reinici
  també dels bots amagats i conservar nombre configurat.
  Requisits: RF-30, RF-32, RF-37. Escenaris: GS-25, GS-29.
  Dependència: 3.1. Verificació: pytest del motor amb saldos controlats i
  comprovació que l'estat del jugador queda intacte.

- [x] **3.3 - Repartiment ampliat i ordre de torns.** Generalitzar el
  repartiment a jugador, bots per seient i crupier en dues voltes, i resoldre
  els torns dels bots per ordre de seient en tancar el torn del jugador.
  Requisits: RF-31, RF-33. Escenaris: GS-22, GS-23. Dependència: 3.2.
  Verificació: pytest de l'ordre inicial amb baralla completa prefixada per
  les 8 cartes de GS-22, bucles de GS-23 i consum successiu amb dos bots que
  demanen. Amb 0 bots l'ordre i els resultats de GS-02 no canvien.

- [x] **3.4 - Condició del torn del crupier.** Substituir la condició actual
  per la regla general: només juga si queda una mà sense natural ni excés
  pendent de comparació. Si l'humà té natural, iniciar executa bots i possible
  crupier automàticament; si el crupier té natural, no hi ha torns addicionals.
  Requisits: RF-33, RF-34, RF-17 ampliat. Escenaris: GS-24, GS-27, GS-28.
  Dependència: 3.3. Verificació: pytest de les quatre combinacions de jugador
  passat o plantat amb bot passat o plantat, totes les branques de naturals
  i regressió de GS-04 i GS-06 amb 0 bots.

- [x] **3.5 - Liquidació i comptadors dels bots.** Liquidar cada seient una
  sola vegada amb el retorn brut de la secció 2, naturals inclosos, i
  actualitzar els seus comptadors. Liquidar tota la taula atòmicament, amb
  imports independents; registrar a l'historial humà els punts finals del
  crupier encara que l'humà s'hagi passat abans dels bots.
  Requisits: RF-35, RF-18, RF-20 ampliat, RNF-07.
  Escenaris: GS-24, GS-25, GS-28, GS-30. Dependència: 3.4.
  Verificació: pytest dels pagaments i comptadors per seient, naturals i
  repetició de tancament, sense transferències ni registres duplicats.

- [x] **3.6 - Endpoint de configuració de taula.** Implementar
  POST /api/taula amb l'ordre de validació de la secció 8, rebuig 409 fora de
  PREPARADA i 400 amb `Configuracio de bots invalida`. Incrementar la revisió
  una sola vegada, també si el nombre no canvia, sense restablir dades.
  Requisits: RF-28, RF-29, RF-30, RNF-03, RNF-07.
  Escenaris: GS-21, GS-29, GS-30.
  Dependència: 3.5. Verificació: pytest HTTP de totes les files invàlides i de
  la doble petició amb la mateixa revisió.

- [x] **3.7 - Vista pública ampliada.** Afegir la llista `bots` ordenada per
  seient amb els camps de la secció 11.2, buida amb 0 bots, sense enviar mai
  cartes del crupier ocultes ni la baralla pendent.
  Requisits: RF-36 (dades), RNF-02, RNF-03.
  Escenaris: GS-22, GS-25, GS-27, GS-28, GS-29, GS-30.
  Dependència: 3.6. Verificació: pytest del JSON amb 0, 1 i 2 bots i inspecció
  que amb 0 bots els camps anteriors són equivalents a v2 i només s'afegeix
  la llista buida; verificar cartes/resultats buits dels retirats.

- [x] **3.8 - Dibuix dels seients al Canvas.** Ampliar `src/static/render.js`
  per dibuixar cada seient amb nom, personalitat, cartes, punts, aposta fixa,
  saldo, resultat i marca de retirat, a partir de la vista pública.
  Requisits: RF-36, RNF-01, RNF-05. Escenari: GS-26. Dependència: 3.7.
  Verificació: pytest existent i comprovació manual a 1280x720 i 390x844 amb
  0, 1 i 2 bots.

- [x] **3.8b - Control de taula, resum textual i regles v3.** Afegir el control
  de nombre de bots a `src/static/joc.js`, deshabilitat fora de PREPARADA i
  durant una espera HTTP, incloure els seients al resum textual amb aria-live
  i actualitzar el panell Regles amb personalitats, ordre de torns i
  independència de saldos. Requisits: RF-12, RF-28, RF-38, RNF-06.
  Escenaris: GS-21, GS-26, GS-29. Dependència: 3.8. Verificació: pytest existent i
  comprovació manual de focus, teclat i textos sense revelar la carta oculta.

- [x] **3.9 - Validació de v3.0.** Executar `python -m pytest test -q`, jugar
  sessions amb 0, 1 i 2 bots incloent naturals, bot retirat, jugador passat amb
  bot viu i reinici. Verificar els models 4.5 i 4.6 respecte del motor i
  registrar els resultats reals. Requisits: RF-01 a RF-38 i RNF-01 a RNF-07
  aplicables. Escenaris: GS-01 a GS-30, amb GS-27 com a regressió obligatòria.
  Dependència: 3.8b. Verificació: suite completa i checklist manual registrada.

## Preparació de lliurament

- [x] **F.1 - Instruccions i defensa.** Validar `instruccions.txt` en un
  entorn net del contenidor, comprovar `repositori.txt`, documents finals i
  enllaços; preparar demo de 10 minuts seguint GUIA_EQUIP.md. Crear ZIP sense
  secrets, .git ni dependències instal·lades. No afegir-lo al repositori.
  Dependència: 3.9. Verificació: instal·lació, pytest, arrencada i inspecció del ZIP.

## Evidències d'execució

Afegir una entrada per tasca executada amb aquest format:

```text
Tasca:
Fitxers i comportament modificats:
Requisits i escenaris verificats:
Comandes i resultat real (nombre de proves / errors):
Comprovacions manuals i resultat:
Limitacions o incidències pendents:
```

No inventar captures, resultats, autoria de generació ni commits.

### Tasca 1.1

```text
Tasca: 1.1 - Esquelet Flask i taula inicial
Fitxers i comportament modificats: src/__init__.py (paquet), src/app.py (fàbrica create_app, GET / i GET /api/estat), src/templates/index.html (Canvas, controls HTML, resum textual i regió aria-live), test/conftest.py (fixtures app i client), test/test_inicial.py (3 proves)
Requisits i escenaris verificats: RF-01, RNF-01, RNF-06; GS-01 (estat inicial PREPARADA, mans buides i punts 0). GET /api/estat retorna revisio entera, jugador i crupier buits, ocultes 0, resultat null i cartes_restants null.
Comandes i resultat real (nombre de proves / errors): python -m pytest test -q -> 3 passed in 0.18s, 0 errors.
Comprovacions manuals i resultat: arrencada real amb python -m flask --app src.app run --host 127.0.0.1 --port 5000. GET / -> HTTP 200 amb el Canvas present; GET /api/estat -> HTTP 200 amb {"estat":"PREPARADA","revisio":0,"jugador":{"cartes":[],"punts":0},"crupier":{"cartes":[],"punts":0,"ocultes":0},"resultat":null,"cartes_restants":null}. Procés aturat després de la comprovació.
Limitacions o incidències pendents: no s'ha revisat visualment el Canvas ni el focus al navegador; la representació gràfica, el transport HTTP i la interacció corresponen a les tasques 1.7, 1.7b i 1.7c.
```

### Tasca 1.2

```text
Tasca: 1.2 - Cartes, baralla i puntuació
Fitxers i comportament modificats: src/joc.py (motor independent de Flask amb PALS, VALORS, Carta immutable, crear_baralla de 52 cartes úniques, Baralla amb barreja, extracció sense repeticions, baralla controlada injectable i cartes_restants, i calcular_punts amb ajust de múltiples asos); test/test_joc.py (13 proves noves).
Requisits i escenaris verificats: RF-02 (baralla), RF-03 (puntuació) i RNF-04 (baralla controlada només injectable per constructor, sense exposició HTTP); GS-02 pel que fa a la baralla de 52 cartes úniques i GS-03 amb tots els exemples A,K=21; A,6=17; A,A,9=21; A,A,9,K=21; A,6,K=17; K,Q,2=22. S'afegeix el cas de mínim quan totes les puntuacions superen 21 (A,A,K,Q=22) i casos de màxim sense passar-se amb múltiples asos (A,A,A=13; A,A,A,A=14).
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_joc.py -q -> 13 passed in 0.17s, 0 errors. python -m pytest test -q -> 16 passed in 0.30s, 0 errors.
Comprovacions manuals i resultat: no aplicable en aquesta tasca; només s'ha verificat el motor amb pytest. No s'ha arrencat el navegador perquè encara no hi ha integració de ronda ni representació Canvas en aquesta tasca.
Limitacions o incidències pendents: el repartiment inicial, l'ordre de torns, la vista pública i l'ocultació corresponen a les tasques 1.3 i 1.4; la barreja empra random i les proves deterministes injecten una Baralla controlada.
```

### Tasca 1.3

```text
Tasca: 1.3 - Sessions i vista pública
Fitxers i comportament modificats: src/sessions.py (Sessio amb identificador opac, revisio, bloqueig RLock per sessió i camp ronda pendent; MagatzemSessions en memòria amb creació sota bloqueig i consulta per identificador); src/app.py (correcció de SECRET_KEY amb comprovació explícita de None en lloc de setdefault, magatzem a app.extensions, GET /api/estat que crea o recupera la sessió, cookie sessio HttpOnly/SameSite=Lax i vista pública serialitzada); test/test_sessions.py (10 proves noves).
Requisits i escenaris verificats: RNF-02 (la vista pública no inclou baralla, pals ni cartes ocultes), RNF-03 (sessions aïllades per cookie i recuperació de l'estat en recarregar, inclosa una revisió no nul·la), RNF-04 (no existeix cap ruta de baralla controlada) i RNF-07 (infraestructura de revisió i bloqueig per sessió); GS-09 per aïllament, recuperació i absència d'endpoint de baralla, i GS-02 pel que fa a la vista pública inicial. Es verifica que SECRET_KEY no queda a None després de create_app.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_sessions.py -q -> 10 passed in 0.38s, 0 errors. python -m pytest test -q -> 26 passed in 0.37s, 0 errors.
Comprovacions manuals i resultat: no aplicable en aquesta tasca; la cookie, l'aïllament i la serialització s'han comprovat amb el client de proves de Flask i inspecció del JSON. No s'ha arrencat el navegador perquè la ronda i la representació Canvas corresponen a tasques posteriors.
Limitacions o incidències pendents: la ronda, les cartes ocultes reals i les mutacions de revisió corresponen a la tasca 1.4; el bloqueig per sessió ja existeix però la seva prova de concurrència completa s'abordarà quan hi hagi mutacions.
```

### Tasca 1.4

```text
Tasca: 1.4 - Iniciar ronda i validar peticions
Fitxers i comportament modificats: src/joc.py (Carta.a_diccionari i classe Ronda amb repartiment altern jugador/crupier, estat TORN_JUGADOR, carta del crupier oculta i vista pública amb cartes_restants); src/app.py (POST /api/ronda amb validació de JSON i revisió, sessió existent, estat PREPARADA, increment únic de revisió, bloqueig de sessió i baralla injectable per a proves); test/test_ronda.py (13 proves noves).
Requisits i escenaris verificats: RF-02 (baralla nova i repartiment altern), RF-04 (només la primera carta del crupier visible i punts visibles), RF-13 (accions incompatibles amb 409 Accio no permesa), RNF-02 (la resposta no conté la carta oculta, el seu pal ni el total real del crupier) i RNF-07 (revisió i peticions repetides o simultànies). GS-02 verificat amb baralla controlada 10,9,7,K: jugador 10 i 7 amb 17 punts, crupier visible 9 amb 9 punts i 1 oculta, 48 cartes restants i estat TORN_JUGADOR. GS-08 (inici repetit i doble inici simultani) i GS-18 (format incorrecte amb 400 Peticio invalida) verificats, incloent que cap error modifica cartes, revisió ni estat. No s'ha implementat aposta ni naturals de v2.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_ronda.py -q -> 13 passed in 0.29s, 0 errors. python -m pytest test -q -> 39 passed in 0.53s, 0 errors.
Comprovacions manuals i resultat: no aplicable en aquesta tasca; el repartiment, l'ocultació i els errors s'han comprovat amb el client de proves de Flask i inspecció del JSON. No s'ha arrencat el navegador perquè la representació Canvas correspon a la tasca 1.7.
Limitacions o incidències pendents: el torn del crupier, la comparació de mans, les accions del jugador i la nova ronda corresponen a les tasques 1.5 i 1.6; les apostes i els naturals de v2 no formen part d'aquesta tasca.
```

### Revisió de la tasca 1.4

```text
Tasca: 1.4 - Revisió externa (sense avançar a 1.5)
Fitxers i comportament modificats: src/joc.py (eliminada la línia buida sobrant al final del fitxer, sense canvis de comportament); TASKS.md (resum inicial actualitzat amb 1.1, 1.2, 1.3 i 1.4 completades i registre d'aquesta revisió).
Requisits i escenaris verificats: revisada la concordança de RF-02, RF-04, RF-13, RNF-02 i RNF-07 amb src/app.py (POST /api/ronda) i src/joc.py (Ronda i vista_publica); GS-02, GS-08 (inici) i GS-18 (format) coberts per test/test_ronda.py. No s'ha modificat AGENTS.md ni SPECIFICATIONS.md.
Comandes i resultat real (nombre de proves / errors): python -m pytest test -q -> 39 passed in 0.58s, 0 errors. git diff --check -> sense eixides (codi 0) després de la correcció; abans detectava src/joc.py:111: new blank line at EOF.
Comprovacions manuals i resultat: no aplicable; revisió de codi i del JSON amb el client de proves de Flask. No s'ha arrencat el navegador.
Limitacions o incidències pendents: cap incidència a la tasca 1.4. Sense commit ni push per instrucció; tasques 1.5 i posteriors continuen pendents.
```

### Tasca 1.5

```text
Tasca: 1.5 - Torn automàtic i comparador
Fitxers i comportament modificats: src/joc.py (mètodes punts_jugador i punts_crupier, torn intern _jugar_crupier que demana mentre el total és inferior a 17 i es planta amb 17 o més inclòs el 17 suau, i resoldre que revela la carta oculta, resol l'excés del jugador com a derrota sense demanar al crupier, compara les mans i fixa un resultat únic amb estat RESOLTA); test/test_torn_automatic.py (10 proves noves). No s'ha tocat cap ruta HTTP ni s'ha implementat apostes ni naturals.
Requisits i escenaris verificats: RF-06 (jugador passat: es revela la mà del crupier i es resol derrota sense donar-li cartes), RF-08 (crupier demana fins a 17 i es planta amb 17 dur o suau), RF-09 (victòria per excés del crupier o més punts, empat amb els mateixos punts i derrota amb menys) i RF-10 pel que fa al motor (estat RESOLTA, mans finals visibles i resultat victoria/derrota/empat; el missatge textual Has guanyat/Has perdut/Empat correspon a la UI de la tasca 1.7). GS-05 verificat amb les quatre files (crupier 18 amb 1 carta demanada; A,6=17 suau amb 0; 10,7=17 amb 0; A,5,K,2=18 amb 2) i GS-06 amb les quatre files (18-22 victòria, 20-18 victòria, 18-18 empat, 18-20 derrota). Comprovada també la resolució única: repetir resoldre no torna a demanar ni canvia el resultat.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_torn_automatic.py -q -> 10 passed in 0.27s, 0 errors. python -m pytest test -q -> 49 passed in 0.66s, 0 errors. git diff --check -> sense eixides (codi 0).
Comprovacions manuals i resultat: no aplicable en aquesta tasca; el motor s'ha verificat amb pytest i baralles deterministes injectades. No s'ha arrencat el navegador perquè la representació Canvas correspon a la tasca 1.7.
Limitacions o incidències pendents: les accions del jugador (demanar i plantar-se), la nova ronda i els endpoints /api/demanar, /api/plantar i /api/nova-ronda corresponen a la tasca 1.6; els missatges textuals del resultat i el Canvas corresponen a la tasca 1.7. Sense commit ni push per instrucció.
```

### Tasca 1.6

```text
Tasca: 1.6 - Accions del jugador i nova ronda
Fitxers i comportament modificats: src/app.py (rutes POST /api/demanar, /api/plantar i /api/nova-ronda; helper executar_accio amb validació de JSON i revisió entera abans de resoldre la sessió, acció compatible sota bloqueig i increment únic de revisió; accions _accio_demanar, _accio_plantar i _accio_nova_ronda); src/joc.py (mètodes demanar, que rebutja l'acció amb 21 o més i resol en arribar a 21, i plantar, que resol el torn automàtic; resoldre publica el resultat estructurat {"tipus": victoria/derrota/empat, "motiu": exces/comparacio"}); test/test_accions.py (34 proves HTTP noves); test/test_torn_automatic.py (adaptades les expectatives al format estructurat de resultat, sense canviar els casos).
Requisits i escenaris verificats: RF-05 (demanar amb menys de 21 afegeix la carta i recalcula), RF-06 (passar-se revela la mà inicial del crupier sense fer-lo jugar i resol derrota per excés), RF-07 (plantar-se o arribar a 21 després de demanar executa el crupier), RF-08 i RF-09 (torn del crupier i comparació ja verificats a 1.5), RF-10 (estat RESOLTA amb mans finals i resultat estructurat), RF-11 (Nova ronda només des de RESOLTA deixa PREPARADA), RF-13 i RNF-07 (409 Accio no permesa sense canvis, validació JSON/revisió 400 Peticio invalida, revisió una vegada per mutació i doble plantar simultani amb un sol èxit). GS-04 verificat amb 5,6+3=14 TORN_JUGADOR i 10,8+K=28 RESOLTA; GS-05/GS-06 verificats per HTTP amb les quatre files de comparació; GS-07 (Nova ronda); GS-08 amb demanar/plantar/nova-ronda fora d'estat; GS-18 amb 21 inicial v1 on demanar retorna 409, es pot plantar i 21 després de demanar resol. Contracte de la secció 8: el resultat públic distingeix tipus i motiu, amb excés per jugador o crupier passats i comparació per la resta, sense convertir-lo en una cadena genèrica. No s'ha implementat aposta, naturals ni bots.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_accions.py -q -> 34 passed in 0.53s, 0 errors. python -m pytest test -q -> 83 passed in 1.09s, 0 errors. git diff --check -> sense eixides (codi 0).
Comprovacions manuals i resultat: no aplicable en aquesta tasca; les rutes, els errors i el JSON s'han comprovat amb el client de proves de Flask. No s'ha arrencat el navegador perquè la interacció visual correspon a les tasques 1.7 i 1.7b.
Limitacions o incidències pendents: el dibuix Canvas, el transport HTTP del navegador i els textos de resultat corresponen a les tasques 1.7, 1.7b i 1.7c; les apostes i els naturals de v2 no formen part d'aquesta tasca. Sense commit ni push per instrucció.
```

### Tasca 1.7

```text
Tasca: 1.7 - Dibuix de joc Canvas
Fitxers i comportament modificats: src/static/render.js (mòdul ES amb export function renderitzar(dades) i exposició window.renderitzar; dibuixa fons de taula verd, capçalera i estat, mans de jugador i crupier, cartes, reversos, punts i missatge de resultat a partir de la vista pública; no calcula regles ni llegeix cartes ocultes, només usa crupier.cartes i crupier.ocultes); src/static/estil.css (estil extret de la plantilla i ampliat: fons, tauler, textos, controls i focus visible); src/templates/index.html (enllaç a estil.css i script type=module de render.js, sense estil inline); test/test_render.py (2 proves d'integració: la pàgina enllaça els recursos i Flask els serveix amb el tipus correcte).
Requisits i escenaris verificats: RF-01 (representació Canvas sense frameworks), RF-04 (mans i punts visibles; el crupier es dibuixa amb les cartes visibles i el comptador d'ocultes), RF-10 (missatge Has guanyat/Has perdut/Empat a partir del resultat estructurat), RNF-01 i RNF-02 (el mòdul només consumeix la vista pública i no accedeix a dades de cartes ocultes); GS-01 (taula preparada), GS-02 (mans i reversos) i GS-06 (missatge de resultat) coberts per la representació.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_render.py -q -> 2 failed abans d'implementar (recursos absents); després de crear els fitxers, 2 passed in 0.26s, 0 errors. python -m pytest test -q -> 85 passed in 1.13s, 0 errors. git diff --check -> sense eixides (codi 0).
Comprovacions manuals i resultat: no s'ha pogut fer inspecció visual dins del contenidor perquè no hi ha navegador, node, Playwright ni Selenium instal·lats. La comprovació visual amb estats controlats queda delegada a Codex amb Playwright fora del contenidor; es pot cridar window.renderitzar(dades) o importar { renderitzar } des de /static/render.js.
Limitacions o incidències pendents: el transport HTTP, els controls i l'adaptació/resum textual corresponen a les tasques 1.7b i 1.7c. Sense commit ni push per instrucció.
```

### Comprovacio visual de Codex - tasca 1.7

Playwright extern amb Chrome existent (Browser plugin not available), http://localhost:5000, viewport 1280x720. Verificades identitat de pagina Blackjack, contingut visible, ausencia de pagina en blanc o overlay, i consola sense errors. S ha cridat renderitzar amb les vistes publiques reals de PREPARADA i TORN_JUGADOR obtingudes de Flask: taula verda, cartes llegibles, punts i revers del crupier visibles. Captura guardada fora del repositori. Els controls HTTP i el resum textual encara corresponen a 1.7b/1.7c.

### Tasca 1.7b

```text
Tasca: 1.7b - Transport HTTP i controls
Fitxers i comportament modificats: src/static/api.js (transport fetch same-origin; GET /api/estat amb cache no-store; POST /api/ronda, /api/demanar, /api/plantar i /api/nova-ronda amb {revisio}; ErrorApi amb tipus xarxa/http/resposta i estat HTTP; lectura i validació del JSON); src/static/joc.js (entrada del navegador: importa renderitzar i l'API, carrega l'estat inicial automàticament en mòdul, connecta els quatre botons, bloqueja controls durant la petició, desactiva Repartir fora de PREPARADA, Demanar fora de TORN_JUGADOR o amb 21+, Plantar fora de TORN_JUGADOR i Nova ronda fora de RESOLTA, actualitza resum/resultat textual i recupera l'estat amb GET després d'una resposta perduda o un 409, sense mutar l'estat local optimistament); src/templates/index.html (carrega joc.js com a mòdul d'entrada i afegeix la regió d'estat d'errors); src/static/estil.css (estil de la regió d'errors); test/test_render.py (proves d'integració dels mòduls i servei estàtic).
Requisits i escenaris verificats: RF-05 (demanar només disponible amb menys de 21), RF-07 (plantar-se disponible a TORN_JUGADOR), RF-11 (Nova ronda només a RESOLTA), RF-13 (controls desactivats segons l'estat i recuperació davant 409), RNF-07 (bloqueig de controls durant la petició, una sola mutació per clic i revisió de l'últim estat); GS-04 a GS-08 coberts pel flux HTTP i pels controls; el resultat textual Has guanyat/Has perdut/Empat i el resum s'actualitzen a partir del JSON. No s'ha implementat Regles (1.8), adaptació de viewports (1.7c), apostes ni bots.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_render.py -q -> 2 failed i 2 passed abans d'implementar (enllaç a joc.js i mòduls absents); després de l'ajust de la prova de 1.7, 3 passed in 0.30s, 0 errors. python -m pytest test -q -> 86 passed in 1.26s, 0 errors. git diff --check -> sense eixides (codi 0).
Comprovacions manuals i resultat: no s'ha pogut executar el navegador dins del contenidor (sense navegador, node, Playwright ni Selenium). El smoke de càrrega, recàrrega, doble clic i fallada de xarxa queda delegat a Codex. La lògica de recuperació es limita a tornar a consultar GET /api/estat i representar el JSON retornat; no s'inventa cap estat.
Limitacions o incidències pendents: la comprovació visual i la simulació de xarxa al navegador queden pendents del smoke de Codex; l'adaptació de viewports i el resum textual complet corresponen a 1.7c. Sense commit ni push per instrucció.
```

### Smoke de Codex - tasca 1.7b

Playwright extern i Chrome existent, http://localhost:5000, 1280x720. Flux real amb botons: Repartir -> Demanar -> Plantar -> RESOLTA amb missatge -> Nova ronda -> PREPARADA. Verificats recarrega amb resultat conservat, doble clic amb una sola revisio addicional i resposta perduda simulada despres que el servidor apliqui iniciar: el client recupera TORN_JUGADOR amb GET sense tornar a repartir. Sense errors JavaScript ni overlay; captura fora del repositori. Proves de viewports i accessibilitat detallada a 1.7c.

### Tasca 1.7c

```text
Tasca: 1.7c - Adaptacio i acces textual
Fitxers i comportament modificats: src/static/render.js (renderitzar(dades) conservat; geometria i fonts calculades a partir de getBoundingClientRect i devicePixelRatio, mida de carta ajustada al nombre de cartes, redistribucio en resize/ResizeObserver, fons, capcalera, etiquetes, insignies, cartes, reversos, estat central i resultat adaptats a l'amplada i alcada reals); src/static/joc.js (resum textual ampliat amb valor i pal de cada carta visible, punts del jugador i del crupier, recompte de cartes ocultes sense cap valor real, i resultat amb motiu); src/templates/index.html (aria-atomic al resultat i aria-describedby del Canvas cap al resum); src/static/estil.css (aspect-ratio 16/9 i 4/5 en viewport estret, amplades flexibles, overflow-x contingut i focus visible conservat); test/test_render.py (4 proves d'integracio noves d'etiquetes/aria-live, resum visible i ocult, redimensionament real i adaptacio d'estil).
Requisits i escenaris verificats: RNF-05 (taula i controls adaptats a 1280x720 i 390x844, Canvas redimensionat amb cartes llegibles, sense desplacament horitzontal) i RNF-06 (botons amb etiquetes, focus visible, resum textual de mans visibles i resultat amb aria-live). GS-17 cobert per la logica de presentacio; el resum nomes usa crupier.cartes i crupier.ocultes, mai la carta oculta real.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_render.py -q -> 4 failed i 3 passed abans d'implementar; despres de la implementacio, 7 passed in 0.37s, 0 errors. python -m pytest test -q -> 90 passed in 1.26s, 0 errors. git diff --check -> sense eixides (codi 0).
Comprovacions manuals i resultat: no s'ha pogut executar cap navegador dins del contenidor (sense navegador, node, Playwright, Selenium ni motor JavaScript). La comprovacio visual a 1280x720 i 390x844, el focus amb Tab i l'absencia de solapaments/scroll horitzontal queden delegades al Playwright extern de Codex; no s'han inventat captures ni resultats.
Limitacions o incidencies pendents: la validacio visual i d'accessibilitat al navegador queda pendent del Playwright de Codex. Sense commit ni push per instruccio.
```

### Validacio de Codex - tasca 1.7c

Playwright extern i Chrome a 390x844 i 1280x720. ScrollWidth igual a viewport (390 i 1280); cartes i punts llegibles, sense solapaments; resum amb valors i pals visibles i una carta oculta. Tab mostra focus de 3px i el resultat es publica amb aria-live polite. Ronda completada per botons sense errors JavaScript. Captures fora del repositori. Retirades tres proves que nomes buscaven cadenes de funcions/propietats al JS/CSS: no demostraven comportament. Conservada prova del contracte HTML accessible. Suite final despres de la revisio: python -m pytest test -q -> 87 passed in 1.57s; git diff --check net.

### Tasca 1.8

```text
Tasca: 1.8 - Regles consultables
Fitxers i comportament modificats: src/templates/index.html (dialog natiu id=dialeg-regles amb aria-labelledby=titol-regles, seccions Objectiu, Baralla, Valor de les cartes, El teu torn, El crupier i Resultat, i boto Tancar; boto-regles amb aria-controls=dialeg-regles i aria-expanded); src/static/joc.js (obrir_regles amb showModal i fallback a l'atribut open, tancar_regles, cancel/Escape amb preventDefault, event close que restableix aria-expanded i retorna el focus al boto obridor; cap crida a l'API ni mutacio de l'estat); src/static/estil.css (estil del dialog, backdrop, titols i boto); test/test_regles.py (3 proves de contingut, accessibilitat i absencia de termes de v2).
Requisits i escenaris verificats: RF-12 (obrir i tancar Regles sense alterar la ronda; el contingut descriu les regles vigents de v1: objectiu, baralla nova de 52 cartes cada ronda, valors del 2 al 10, figures a 10 i as 1 o 11, demanar i plantar-se, crupier S17 amb 17 suau inclos, derrota per exces de 21, comparacio de punts i empat) i RNF-06 (boto HTML amb etiqueta, focus visible heretat, aria-expanded i aria-controls, focus inicial al boto Tancar i retorn al boto obridor; el dialog natiu conté el focus). GS-07 (consultar regles sense canvis) i GS-17 (acces per teclat i focus) coberts pel contracte; no s'anuncien apostes, pagament 3:2 ni naturals, encara inexistents a v1.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_regles.py -q -> 3 passed in 0.35s, 0 errors. python -m pytest test -q -> 90 passed in 1.25s, 0 errors. git diff --check -> sense eixides (codi 0).
Comprovacions manuals i resultat: no s'ha pogut executar el navegador dins del contenidor (sense navegador, node, Playwright ni motor JavaScript). L'obertura/tancament, Escape, captura i retorn del focus i l'absencia de peticions API queden delegats al Playwright extern de Codex; no s'han inventat captures ni resultats. Les proves automatices verifiquen el contingut del dialog i el contracte d'accessibilitat servit per Flask, no el comportament del DOM en execucio.
Limitacions o incidences pendents: la comprovacio visual i d'accessibilitat al navegador queda pendent del Playwright de Codex. Sense commit ni push per instruccio.
```

### Smoke de Codex - tasca 1.8

La primera comprovacio de Codex va obrir el dialeg, pero Tab va deixar el focus fora de la pagina i la comprovacio es va interrompre abans de validar Escape i retorn. Detectat tambe el favicon absent. No es dona aquest primer smoke per superat; la correccio i la repeticcio verificada consten a continuacio.

### Correccio de la tasca 1.8 - gestio de Tab i favicon

```text
Tasca: 1.8 - Correccio del focus amb Tab al dialeg de regles i favicon local
Fitxers i comportament modificats: src/static/joc.js (listener keydown al dialeg i helper obtenir_controls_focusables; Tab i Shift+Tab es gestionen explicitament amb preventDefault i es mou el focus entre els controls focusables del dialeg, amb un unic boto sempre al de Tancar; Escape es manté pel event cancel i el tancament retorna el focus a boto-regles; cap crida a l'API ni mutacio de l'estat); src/templates/index.html (link rel=icon amb data URI SVG local al head perque el navegador no demani /favicon.ico); test/test_render.py (prova del contracte HTML servit que declara la icona, sense cap prova que nomes busqui noms o cadenes dins del JS).
Requisits i escenaris verificats: RF-12 (obrir/tancar Regles sense alterar la ronda) i RNF-06 (focus accessible i focus visible), GS-07 i GS-17. La correccio evita que Tab tregui el focus de la pagina i permet que locator(':focus') trobi el boto de Tancar abans d'Escape; el comportament de teclat nomes es pot comprovar amb navegador i queda pendent de la repeticio de QA de Codex.
Comandes i resultat real (nombre de proves / errors): python -m pytest test -q -> 91 passed in 1.70s, 0 errors (abans de la correccio, 90 passed in 1.26s). git diff --check -> sense eixides (codi 0). No s'ha executat cap navegador dins del contenidor (sense navegador, node, Playwright ni motor JavaScript).
Comprovacions manuals i resultat: no s'ha pogut fer cap comprovacio amb navegador dins del contenidor. Codex repetira el QA amb Playwright/Chrome per confirmar que Tab/Shift+Tab mantenen el focus dins del dialeg, que Escape tanca i retorna a boto-regles, que no hi ha peticions API i que /favicon.ico ja no retorna 404. No s'inventen captures ni resultats de navegador.
Limitacions o incidences pendents: la verificacio real de focus i del favicon al navegador queda delegada a Codex. Sense commit ni push per instruccio; no s'anticipa la tasca 1.9 ni funcions posteriors.
```

### Repeticio verificada de Codex - tasca 1.8

Playwright/Chrome a 1280x720 i 390x844: Tab i Shift+Tab mantenen boto-tancar-regles; Escape tanca i retorna el focus a boto-regles; Tancar funciona en mobil. Zero peticions API del panell, JSON de partida identic abans/despres, consola sense errors i cap recurs amb resposta 404. Captura fora del repositori. Correccio de focus validada i suite de 91 proves passada.

### Tasca 1.9

```text
Tasca: 1.9 - Validacio de v1.0
Fitxers i comportament modificats: test/test_validacio_v1.py (7 proves noves de validacio de v1: contracte public v1 exacte, absencia de camps i endpoint de v2, cicle d'estats public del model 4.3 i 21 inicial no natural); TASKS.md (resum inicial i registre d'aquesta tasca). Cap canvi de produccio: el motor i les rutes ja complien v1.
Requisits i escenaris verificats: RF-01 a RF-13 i RNF-01 a RNF-07 aplicables. Es verifica que la vista publica nomes conte els sis camps de v1 (estat, revisio, jugador, crupier, resultat, cartes_restants) i cap camp de v2 (saldo_meitats, aposta_meitats, estadistiques, historial, bots), que no existeix POST /api/reiniciar, i que les accions de tancament es rebutgen amb 409 a PREPARADA. Model 4.3: PREPARADA -> TORN_JUGADOR (ronda) -> TORN_JUGADOR (demanar <21) -> RESOLTA (plantar) -> PREPARADA (nova-ronda), amb una revisio mes per mutacio i GET estable. Regla v1 de 21: una ma A,K queda TORN_JUGADOR, no es pot demanar (409) i en plantar-se resol per comparacio (victoria 21 vs 18) sense cap motiu natural. Els models 4.1 (crupier S17), 4.2 (flowchart de resolucio) i 4.4 (model conceptual) queden coberts per test_torn_automatic.py, test_accions.py i test_ronda.py; GS-01 a GS-09, GS-17 i GS-18 en v1.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_validacio_v1.py -q -> 7 passed in 0.13s, 0 errors. python -m pytest test -q -> 98 passed in 0.52s, 0 errors. No s'ha executat git diff --check perque el directori no es un repositori Git; no s'inventa cap resultat de Git.
Comprovacions manuals i resultat: arrencada real amb python -m flask --app src.app run --host 127.0.0.1 --port 5000 i ronda completa per HTTP amb curl i cookiejar: GET / -> 200; GET /api/estat -> 200 PREPARADA revisio 0; POST /api/ronda -> 200 TORN_JUGADOR revisio 1 (jugador 14, crupier visible 2 amb 1 oculta, 48 cartes restants); POST /api/plantar -> 200 RESOLTA revisio 2 (crupier 21, derrota per comparacio, 46 restants); POST /api/nova-ronda -> 200 PREPARADA revisio 3; POST /api/reiniciar -> 404. Proces aturat despres de la comprovacio. Cap camp de v2 al JSON real.
Limitacions o incidencies pendents: no hi ha navegador dins del contenidor, aixi que la revisio visual del Canvas, el teclat i l'accessibilitat al navegador no es poden verificar aqui i queden delegades al Playwright extern de Codex, com a les tasques 1.7c i 1.8. Sense commit ni push per instruccio; no s'anticipa la tasca 2.1 ni funcions de v2.
```

### Tasca 2.1

```text
Tasca: 2.1 - Saldo i aposta validada
Fitxers i comportament modificats: src/sessions.py (Sessio.saldo_meitats inicial 2000 mitges fitxes = 1000 fitxes); src/joc.py (Ronda rep aposta_meitats i la inclou a vista_publica); src/app.py (vista_inicial i vista_publica inclouen saldo_meitats i aposta_meitats; POST /api/ronda valida una aposta entera en fitxes entre 10 i el saldo, la converteix a mitges fitxes, la descompta una sola vegada i crea la ronda; helper _validar_aposta). Proves: test/test_aposta.py (11 proves noves) i adaptacio dels inicis de v1 amb aposta 10 a test_ronda.py, test_accions.py, test_sessions.py, test_inicial.py i test_validacio_v1.py, mes l'ampliacio del contracte public amb saldo_meitats i aposta_meitats.
Requisits i escenaris verificats: RF-14 pel que fa al saldo inicial de 1000 fitxes (l'aposta proposada 10, les estadistiques a zero i l'historial buit corresponen a 2.6, 2.3 i 2.4); RF-15 (aposta entera 10..saldo, descompte unic i impossible de modificar durant la ronda); RF-16 (HTTP 400 Aposta invalida sense repartir ni alterar cap dada) i RNF-07 (revisio i bloqueig de sessio, amb doble inici concurrent). GS-10 verificat: aposta 50 deixa saldo 950 fitxes (1900 meitats) i aposta 50 (100 meitats); es rebutgen absent, 0, -10, 9, 1001, 10.5, text, true, false i None; s'accepten 10, 11 i 1000. GS-08 pel cobrament unic. Ordre de validacio de la seccio 8: revisio invalida 400 Peticio invalida, estat diferent de PREPARADA 409 Accio no permesa i nomes despres aposta 400 Aposta invalida. Les proves comproven que un error conserva saldo, revisio, mans i estat.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_aposta.py -q -> 11 passed in 0.13s, 0 errors. python -m pytest test -q -> 118 passed in 0.66s, 0 errors (abans 98). No s'executa git diff --check perque el directori no es un repositori Git; no s'ha fet cap commit ni push.
Comprovacions manuals i resultat: servidor real a 127.0.0.1:5010 i curl (el port 5000 tenia un proces previ amb codi vell, de manera que el primer smoke es va descartar i no es te en compte). GET /api/estat -> saldo_meitats 2000 i aposta_meitats 0. POST /api/ronda amb aposta 0 -> 400 Aposta invalida sense canvis. POST /api/ronda amb aposta 50 -> 200, saldo_meitats 1900, aposta_meitats 100, estat TORN_JUGADOR. Reintent amb revisio 1 -> 409 Accio no permesa. Revisio true amb aposta 0 -> 400 Peticio invalida. Proces propi aturat despres de la comprovacio.
Limitacions o incidences pendents: 2.1 no liquida retorns ni implementa naturals, estadistiques, historial, reinici ni la interficie d'aposta; en iniciar nomes es descompta l'aposta i la liquidacio (naturals 3:2 inclos) arriba a 2.2. No hi ha navegador dins del contenidor, aixi que la UI d'aposta i saldo queda per al Playwright extern. El preambul de l'increment 2 demana registrar canvis al Git, pero el directori no es un repositori i no s'ha fet cap commit; s'han revisat les seccions 2 i 6 abans d'implementar. Sense commit ni push; no s'anticipa la tasca 2.2.
```

### Tasca 2.2

```text
Tasca: 2.2 - Naturals i liquidació exacta
Fitxers i comportament modificats: src/joc.py (funció es_natural d'As + 10/J/Q/K amb exactament dues cartes; Ronda resol automàticament en repartir si alguna mà és natural, prioritzant empat de dos naturals, victòria natural del jugador i derrota davant natural del crupier abans de qualsevol acció; resoldre revela les mans i evita que el crupier robi amb natural; retorn_brut_meitats amb derrota 0, empat 1x, victòria 2x i natural guanyador 2,5x, i benefici_net_meitats; indicador liquidada); src/app.py (helper _liquidar_ronda que abona el retorn brut al saldo una sola vegada en iniciar amb natural o en demanar/plantar que resol); test/test_naturals.py (19 proves: GS-11 motor i HTTP, GS-12 liquidació exacta incloent aposta senar 11, natural sense robatori del crupier, 21 de tres cartes no natural, retorn i benefici, bloqueig d'accions amb natural i repetició de tancament sense doble pagament); test/test_accions.py (cas de 21 inicial A,K actualitzat a natural v2), test/test_validacio_v1.py (cas històric GS-18 convertit a 21 de tres cartes no natural) i test/test_aposta.py (ronda de pèrdua perquè demanar/plantar no alterin el saldo de la derrota).
Requisits i escenaris verificats: RF-17 (natural = dues cartes As + 10; es revelen les mans i es resol immediatament amb prioritat: dos naturals empaten, el natural guanya qualsevol 21 de tres cartes i el natural del crupier derrota el jugador) i RF-18 (retorn brut exacte una sola vegada: derrota 0, empat 1x, victòria 2x, natural 2,5x; aposta senar 11 dona 2033 mitges fitxes = 1016,5 fitxes i benefici 33 mitges; saldo resultant sense arrodonir). RNF-07 (la liquidació va dins del bloqueig de sessió, la revisió puja una vegada i repetir el tancament retorna 409 sense tornar a pagar). GS-11 (A,K vs A,Q empat natural; A,K vs 10,9 victòria natural; 10,9 vs A,Q derrota natural), GS-12 (derrota 950, empat 1000, victòria 1050, natural 1075, natural amb aposta 11 1016,5) i GS-18 (el 21 inicial A,K passa a natural a v2; el 21 de tres cartes continua resolent per comparació sense pagament de natural).
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_naturals.py -q -> 19 passed in 0.12s, 0 errors. python -m pytest test -q -> 137 passed in 0.66s, 0 errors (abans 118). No s'executa git diff --check perquè el directori no és un repositori Git; no s'ha fet cap commit ni push.
Comprovacions manuals i resultat: servidor real a 127.0.0.1:5011 i 5012 amb curl i cookiejar. GET /api/estat -> PREPARADA saldo 2000; POST /api/ronda amb aposta 10 -> TORN_JUGADOR, aposta 20 mitges, saldo 1980 i 48 cartes restants; POST /api/plantar d'una ronda perduda 8 vs 18 -> RESOLTA, derrota per comparació, saldo 1980 (retorn 0). La liquidació de naturals, empats i victòries deterministes s'ha verificat amb pytest HTTP i baralles injectades, no amb el servidor aleatori. Processos propis aturats després de cada comprovació.
Limitacions o incidències pendents: no hi ha navegador dins del contenidor; la presentació de benefici net, saldo, estadístiques i historial al navegador correspon a les tasques 2.3, 2.4 i 2.6. Sense commit ni push; no s'anticipa la tasca 2.3.
```

### Tasca 2.3

```text
Tasca: 2.3 - Estadístiques
Fitxers i comportament modificats: src/joc.py (nova classe Estadistiques amb jugades, victories, derrotes, empats i naturals, ratxa de V/D consecutives que un empat posa a zero, percentatge de victories a un decimal i a_diccionari per a la vista pública); src/sessions.py (Sessio inicialitza Estadistiques a zero); src/app.py (la vista pública i la vista inicial inclouen estadistiques; _liquidar_ronda registra el resultat i el natural del jugador una sola vegada, dins del bloqueig i del flag liquidada); test/test_estadistiques.py (9 proves: zero inicial, victoria ordinaria, sequencia GS-13 victoria/derrota/empat/natural amb saldo 2030 mitges, dues victories 2V, empat posa la ratxa a zero, dues derrotes 2D, natural empatat compta natural i empat sense victoria, no actualitzar en demanar sense resoldre i actualitzar una sola vegada); test/test_ronda.py, test/test_sessions.py i test/test_validacio_v1.py (contracte públic ampliat amb el camp estadistiques).
Requisits i escenaris verificats: RF-14 pel que fa als comptadors inicials a zero; RF-19 (en resoldre s'incrementa jugades i exactament un comptador de victoria/derrota/empat, el natural del jugador compta com a natural i també segons el resultat, i s'actualitzen percentatge i ratxa). GS-13: 4 rondes amb aposta 10 (victoria ordinaria, derrota, empat i victoria natural) donen jugades 4, victories 2, derrotes 1, empats 1, naturals 1, percentatge 50,0%, ratxa 1 V i saldo 1015 fitxes; l'empat posa la ratxa a 0; dues victories donen 2 V; dues derrotes donen 2 D; un natural empatat incrementa naturals i empats sense victories; les estadistiques inicials són zero i es conserven en preparar una nova ronda. RNF-07: la seqüència es registra una sola vegada i repetir el tancament retorna 409 sense duplicar comptadors. Forma pública del camp: jugades, victories, derrotes, empats, naturals, percentatge_victories (float d'un decimal, 0.0 sense jugades) i ratxa {tipus: "V"/"D"/null, longitud}.
Comandes i resultat real (nombre de proves / errors): python -m pytest test/test_estadistiques.py -q -> 9 passed in 0.15s, 0 errors. python -m pytest test -q -> 146 passed in 0.78s, 0 errors (abans 137). No s'executa git diff --check perquè el directori no és un repositori Git; no s'ha fet cap commit ni push.
Comprovacions manuals i resultat: servidor real a 127.0.0.1:5013 amb curl i cookiejar. GET /api/estat -> estadistiques a zero (jugades 0, percentatge 0.0, ratxa tipus null). POST /api/ronda amb aposta 10 i POST /api/plantar d'una ronda guanyada per excés del crupier (14 vs 23) -> RESOLTA amb jugades 1, victories 1, percentatge 100.0, ratxa 1 V i saldo 2020 mitges (net +10). Les seqüències deterministes s'han verificat amb pytest HTTP i baralles injectades, no amb el servidor aleatori. Procés propi aturat després de la comprovació.
Limitacions o incidències pendents: no hi ha navegador dins del contenidor; la presentació dels comptadors, percentatge i ratxa al navegador correspon a 2.6b. L'historial de sessió (RF-20) correspon a 2.4. Sense commit ni push; no s'anticipa la tasca 2.4.
```

### Tasca 2.4 - continuacio amb Codex

RF-20, GS-13 i GS-12: historial complet ordenat de mes recent a mes antic, imports en mitges fitxes, naturalesa de la ma, punts finals i saldo resultant. Només s'afegeix en liquidar una ronda i es conserva en consultar/preparar la seguent; una peticio repetida no duplica entrades. Proves de sequencia amb aposta senar i aillament entre clients. Contractes anteriors ampliats amb historial.

Verificacio real: python -m pytest test -q -> 148 passed in 1.66s. git diff --check sense errors.

### Tasca 2.5 - continuacio amb Codex

RF-21/RF-23/RF-13, GS-14 i GS-15: endpoint de reinici reutilitzant validacio i bloqueig de sessio. Restableix saldo, estadistiques i historial, conserva identificador i incrementa revisio; rebutja ronda activa i revisions antigues. Proves amb saldo 0, 9.5 i 10 fitxes. Contracte de rutes de la prova historica ampliat per v2. La confirmacio de la UI es desenvolupa a 2.6c.

Verificacio real: python -m pytest test -q -> 152 passed in 1.77s. git diff --check sense errors.

### Tasca 2.6 - continuacio amb Codex

RF-14 a RF-18, RF-21, RF-25/26/27; GS-10/12/14/19/20. Interficie amb camp numeric, fitxes +10/+25/+50, esborrar, saldo actual i previst, balanc, aposta cobrada i baralla. Nomes POST iniciar cobra fitxes; controls bloquejats durant ronda i validacio de proposta abans de repartir. Playwright/Chrome: esborrar+25+25 mostra proposta50 i saldo1000, previst950; aposta11 arriba al servidor i bloqueja edicio. Vista390x844 sense overflow i consola sense errors. Imports presentats amb decimals exactes de mitja fitxa.

Verificacio real: python -m pytest test -q -> 152 passed in 1.67s. git diff --check sense errors.

### Tasca 2.6b - continuacio amb Codex

RF-19/RF-20/RF-27 i GS-13/17/20. Panells accessibles d estadistiques i historial, imports formatats i llista completa mes recent primer. Playwright: tres rondes reals conservades en recarregar, tres entrades i comptadors coherents; vista controlada de 30 entrades per provar llista desplacable sense perdre files. Layout mobil390px sense overflow, consola sense errors; captures fora del repositori. No es calculen resultats ni percentatges al navegador.

Verificacio real: python -m pytest test -q -> 152 passed in 1.85s. git diff --check sense errors.

### Tasca 2.6c - continuacio amb Codex

RF-12/22/23, GS-07/15/17. Dialeg de reinici amb cancel.lacio segura, Escape, Tab/ShiftTab i retorn del focus; nomes confirmar envia POST i la proposta torna a10. Regles v2: apostes, natural, retorn brut i benefici net. Playwright real: cancel.lar i Escape envien zero reinicis; confirmar n envia exactament un, saldo2000meitats i revisio+1. Regles inclou3:2 i consola sense errors. Prova del contingut de regles adaptada a v2.

Verificacio real: python -m pytest test -q -> 152 passed in 1.91s. git diff --check sense errors.

### Tasca 2.7 - continuacio amb Codex

RF-24, GS-16. D/P reutilitzen clics dels mateixos controls, admeten majuscules i ignoren repeticio, modificadors, peticio en curs, diàlegs i camps editables. Labels i regles mostren els atalls. Playwright real: P resol una vegada; p amb regles obertes i repeat no muten; D en textarea de prova no muta i D majuscula al joc demana exactament una carta/revisio. Sense errors de consola.

Verificacio real: python -m pytest test -q -> 152 passed in 1.78s. git diff --check sense errors.

### Tasca 2.8 - continuacio amb Codex

Validacio v2 RF-01 a RF-27/RNF-01 a07 i GS-01 a20 amb ampliacions. Suite completa i smokes de les tasques2.6/2.6b/2.6c/2.7: apostes, imports exactes, rondes, historial, estadistiques, reinici i teclat. Playwright addicional amb vista controlada de saldo9.5: inici bloquejat, missatge literal correcte i Regles/Reiniciar disponibles, sense errors. Models base: retorns naturals, prioritat, S17 i revisio alineats amb motor. README/guia/instruccions actualitzats a estat executable i autoria real OpenCode/Codex. Els bots encara no estan implementats.

Verificacio real: python -m pytest test -q -> 152 passed in 1.79s. git diff --check sense errors.

### Tasca 3.1 - continuacio amb Codex

RF-30/RF-33 i GS-23. Funcio pura ha_de_demanar amb ma propia i una unica carta visible; sense sessio, Flask, carta oculta ni baralla. PRUDENT aposta10 i AGRESSIU50 definides al motor. Proves de tots els llindars GS-23, mans suaus/dures, visible6/7/as i bloqueig amb21 o exces.

Verificacio real: python -m pytest test -q -> 167 passed in 1.76s. git diff --check sense errors.

### Tasca 3.2 - continuacio amb Codex

RF-30/32/37, GS-25/29. Models Bot i seients persistents per sessio amb personalitats fixes, saldo2000meitats i comptadors propis. Retirada en iniciar sense aposta suficient; cap recarrega per desactivar/reactivar. Reinici restableix tambe bots amagats i conserva nombre habilitat. Proves de limits exactes10/50 i inferiors9.5/49.5, conservacio i independencia del jugador.

Verificacio real: python -m pytest test -q -> 172 passed in 1.66s. git diff --check sense errors.

### Tasca 3.3 - continuacio amb Codex

RF-31/RF-33, GS-22/23. Repartiment en dues voltes: huma, bots participants per seient i crupier; retirats omesos. Bots cobren la seva aposta i executen guardes sobre la mateixa baralla en ordre; repetir torn no consumeix mes cartes. Prova del prefixGS22 amb8 cartes i dues mans bot que roben successivament fins16/19. Sense bots es conserva v2. La continuacio global per naturals i exces es completa a3.4.

Verificacio real: python -m pytest test -q -> 174 passed in 1.82s. git diff --check sense errors.

### Tasca 3.4 - continuacio amb Codex

RF-33/34 i RF-17 ampliat; GS-24/27/28. Crupier juga nomes si queda ma sense natural ni exces pendent de comparacio. Natural huma executa bots dins inici, natural del crupier talla torns, tots naturals eviten robatoris i natural exclusiu del bot espera el torn huma. Comparador pur compartit. Proves de les quatre combinacions d exces, prefixGS24 i tots els casos naturalsGS28; regressions v2 sense bots preservades.

Verificacio real: python -m pytest test -q -> 183 passed in 1.77s. git diff --check sense errors.

### Tasca 3.5 - continuacio amb Codex

RF-35/RNF-07, GS-24/25/28/30. Retorn brut compartit entre huma i bots; liquidacio global sota bloqueig i flag unic. Cada bot actualitza nomes saldo i comptadors propis, retirats no compten, Nova ronda buida mans conservant dades. Historial huma registra punts finals del crupier. Proves dels quatre pagamentsGS25 i cinc taulesGS28, natural huma/bot/crupier, empat i huma passat; repetir peticio no torna a liquidar.

Verificacio real: python -m pytest test -q -> 192 passed in 1.98s. git diff --check sense errors.

### Tasca 3.6 - continuacio amb Codex

RF-28/29/30, GS-21/29/30 i RNF-03/07. POST /api/taula nomes en PREPARADA amb enter0..2, revisio i bloqueig. Errors400/409 en ordre, mateix nombre incrementa revisio sense recarregar bots. Proves de booleans/decimals/null/text/llista invalids, conservacio al ocultar/reactivar i dues peticions simultanies amb un unic exit. Configuracio prohibida a TORN_JUGADOR i RESOLTA.

Verificacio real: python -m pytest test -q -> 202 passed in 2.05s. git diff --check sense errors.

### Tasca 3.7 - continuacio amb Codex

RF-36/RNF-02/03, GS-22/25/27/28/29/30. Camp bots ordenat per seient amb nom, personalitat, cartes publiques, aposta activa, saldo, resultat i comptadors. Sense bots la llista es buida; camps v2 es conserven. Retirats mostren cartes/aposta0/resultatnull i no consumeixen baralla. Proves de52->44/46cartes, crupier encara ocult, sessions independents i reinici. Contracte de proves anteriors ampliat nomes amb bots.

Verificacio real: python -m pytest test -q -> 204 passed in 2.28s. git diff --check sense errors.

### Tasca 3.8 - continuacio amb Codex

RF-36/RNF-01/05, GS-26. Canvas amb seients per crupier, bots i huma; mostra nom, personalitat, punts, cartes publiques, aposta fixa/activa, saldo i resultat o retirada. Layout desktop amb bots en columnes i mobil amb files llegibles. Zero bots conserva el dibuix v2. Playwright real a1280x720/390x844 amb2bots: cap errorJS, scrollWidth390 i captura amb natural del crupier, derrotaPRUDENT i empatnaturalAGRESSIU coherents amb API. Captures fora del repositori. Resum textual i selector es completen a3.8b.

Verificacio real: python -m pytest test -q -> 204 passed in 2.08s. git diff --check sense errors.

### Tasca 3.8b - continuacio amb Codex

RF-12/28/38 i RNF-06, GS-21/26/29. Selector0/1/2 amb configuracio perAPI, bloquejat fora de PREPARADA o durant peticio; resum aria-live amb cartes publiques, personalitats, saldos, resultats i comptadors. Regles condicionals v3 i tractament correcte de naturals amb altres mans pendents. Playwright real: activar2, jugar ambP, una jugada perbot, desactivar/reactivar conserva comptadors, Reglesv3 visibles i resumAGRESSIU, mobil390senseoverflow i zeroerrorsJS.

Verificacio real: python -m pytest test -q -> 204 passed in 2.19s. git diff --check sense errors.

### Tasca 3.9 - continuacio amb Codex

Validacio v3 RF-01a38/RNF-01a07 i GS-01a30. Afegides les14 files completesGS23 amb punts/robatoris, doble tancament simultani amb2bots i pagaments unics, aposta humana invalida sense cobrar bots, reinici de seient amagat i regressio amb tots retirats. Models4.5/4.6 contrastats: guardes, ordre, naturals i liquidacio unica. Playwright real amb1 i2bots, aposta11, rondes i P: huma2jugades, bots2/1jugades; reinici conserva2seients i posa comptadors0; 1280x720/390x844 sense overflow ni errors. Captures finals fora del repositori.

Verificacio real: python -m pytest test -q -> 222 passed in 3.43s. git diff --check sense errors.

### Tasca F.1 - continuacio amb Codex

Instruccions i repositori verificats. Entorn virtual Python3.11 nou dins Docker: instal.lacio de requirements, 222 proves passades en2.36s i arrencada real Flask amb HTTP200, taula2bots, aposta11, ronda completa i reinici. Fixades versions verificades Flask3.1.3, pytest9.2.0 i pytest-flask1.3.0. Contenidor actualitzat per instal.lar nomes Python, sense OpenCode. Guia de defensa de10minuts i autoria real actualitzades. Verificats enllacoslocals, JSON, 6blocsMermaid, 38RF/7RNF/30grupsGS. Manifest ZIP de47fitxers i CRC correctes; paquet final regenerat des del commit amb git archive per excloure .git, caches i entorn virtual. Captures/QA de Chrome consten a les tasques anteriors.

Verificacio real: python -m pytest test -q -> 222 passed in 2.30s. git diff --check sense errors.
