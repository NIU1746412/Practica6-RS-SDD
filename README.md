# Blackjack · Pràctica 6 de Requisits del Software

Aplicació web d'un jugador contra un crupier automàtic, desenvolupada amb
Spec-Driven Development (SDD). Opció 2: Flask + HTML5 Canvas + JavaScript.

**Estat actual: v3.0 jugable i verificada, amb els tres increments implementats.**
La checklist i les comprovacions reals de cada tasca es mantenen a TASKS.md.

## Context per a l'equip

La proposta de Blackjack ja té el vistiplau del professorat, que ha demanat
incorporar alguna funcionalitat addicional sense concretar-la. L'equip ha
escollit afegir atalls de teclat D/P i, posteriorment, una tercera iteració
amb jugadors bot. També s'han formalitzat l'historial de
rondes i el reinici amb confirmació, presents al dibuix de la proposta però
no detallats al seu text. No es pressuposa una nova validació docent d'aquests
detalls; cal poder explicar-los a la defensa.

La proposta original preveia dos increments. El pla actual acordat per l'equip
incorpora un tercer increment addicional:

1. **v1.0, joc bàsic:** baralla, asos, carta oculta, demanar carta, plantar-se,
   crupier automàtic, resultat, regles i representació Canvas.
2. **v2.0, sessió completa:** apostes, saldo, naturals amb pagament 3:2,
   estadístiques, historial, reinici amb confirmació i atalls D/P.
3. **v3.0, jugadors bot:** 0, 1 o 2 bots a la mateixa taula, amb personalitats
   PRUDENT/AGRESSIU, apostes fixes, saldos propis i decisions automàtiques.
   L'humà continua jugant la seva mà; no és un pilot automàtic de la mà humana.
   Amb 0 bots es conserva el comportament v2.

El desenvolupament s'ha iniciat amb OpenCode/BigPickle i ha continuat amb Codex
per decisió de l'equip en esgotar el pla gratuït. L'enunciat original demana
OpenCode/BigPickle; aquí es registra l'eina real utilitzada, sense atribuir-li
treball que no ha fet. Es mantenen pytest, commits per tasca i el contenidor.

## Lectura inicial

1. [SPECIFICATIONS.md](SPECIFICATIONS.md): què fa el sistema, decisions de
   detall, històries, requisits SOPHIST, Mermaid i escenaris Gherkin.
2. [TASKS.md](TASKS.md): tasques atòmiques, ordre, dependències i verificació.
3. [AGENTS.md](AGENTS.md): instruccions per a l'agent que genera el codi.
4. [GUIA_EQUIP.md](GUIA_EQUIP.md): preparació, prompts, Git, defensa i lliurament.
5. [REVISION_APORTACION.md](REVISION_APORTACION.md): revisió dels documents
   aportats per un company, decisions adoptades i errors corregits.
6. [REVISION_NPC.md](REVISION_NPC.md): revisió de la branca NPC-addition i
   correccions de la tercera iteració abans d'integrar-la.

Els tres documents SDD estan redactats en català, seguint el precedent de la
pràctica 5. Cal revisar-los i comprendre'ls entre tots abans de començar.
Les quantitats, contractes d'API i missatges que no apareixien a la proposta
són decisions de detall d'aquesta especificació, no instruccions del professor.

## Com començar

```bash
git clone https://github.com/NIU1746412/Practica6-RS-SDD.git
cd Practica6-RS-SDD
code .
```

Amb Docker Desktop actiu, a VS Code: **Dev Containers: Reopen in Container**.
La configuració procedeix del paquet docent `opcio2_joc.zip` i exposa el port 5000;
actualment instal·la les dependències Python sense requerir OpenCode.
No cal executar cap agent IA per jugar: n'hi ha prou amb Flask.

Per continuar desenvolupant amb Codex:

```text
Llegeix AGENTS.md, SPECIFICATIONS.md i TASKS.md. Executa únicament la
primera tasca pendent amb dependencies completades. Escriu primer les proves aplicables,
implementa el mínim necessari i executa-les. Actualitza TASKS.md amb les
comprovacions reals i registra un commit descriptiu sense prefix per tasca.
```

L'ordre d'arrencada és `python -m flask --app src.app run --host 0.0.0.0 --port 5000`.
L'aplicació ja es pot executar amb aquesta comanda.
L'URL és [http://localhost:5000](http://localhost:5000).

## Verificació i defensa

`python -m pytest test -q` executa les proves de motor i HTTP. Les proves de
navegador amb Chrome/Playwright extern consten a TASKS.md per a 1280×720 i
390×844; no requereixen instal·lar Playwright al projecte.

[DEFENSA.md](DEFENSA.md) inclou el guió de deu minuts i les preguntes de traçabilitat.
L'estat es conserva en memòria: recarregar conserva la sessió, però reiniciar
el servidor la perd. No es necessiten comptes, base de dades ni claus d'API.

## Lliurament

ZIP del projecte amb els tres documents SDD finals, codi i proves generats,
`requirements.txt`, `repositori.txt` i `instruccions.txt`. L'historial real de
commits es consulta al repositori públic. No incloure `.git`, `.venv`, memòries
cau ni credencials al ZIP. La defensa presencial dura 10 minuts.

Els PDFs docents i la proposta original es conserven a la carpeta local de la
pràctica; no es reprodueixen en aquest repositori públic.
