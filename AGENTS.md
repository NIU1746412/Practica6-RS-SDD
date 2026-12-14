# AGENTS.md - Directives per a l'agent de desenvolupament

## Entorn i stack
- Desenvolupament iniciat amb OpenCode/BigPickle i continuat amb Codex per petició de l'equip en esgotar el pla gratuït.
- Python 3.11+, Flask, HTML5 Canvas i JavaScript sense frameworks.
- Estat en memòria al servidor, aïllat per sessió; sense base de dades.
- Dependències autoritzades: les de requirements.txt i biblioteca estàndard.

## Comandes previstes
- Instal·lar dins del contenidor: `python -m pip install -r requirements.txt`.
- Arrencar: `python -m flask --app src.app run --host 0.0.0.0 --port 5000`.
- Proves completes: `python -m pytest test -q`.
- Proves concretes: `python -m pytest test/test_joc.py -q` quan existeixi.
- URL local: `http://localhost:5000`.

## Estructura i convencions
- Fàbrica Flask `create_app` a src/app.py; motor desacoblat a src/joc.py.
- Plantilles a src/templates/; JavaScript i CSS a src/static/; proves a test/.
- Python PEP8; noms i comentaris en català amb identificadors sense accents.
- Textos de la UI en català; respectar literals i rutes de SPECIFICATIONS.md.
- Imports monetaris interns en mitges fitxes enteres, mai float.
- Flask decideix cartes, puntuació, resultat i saldo; Canvas només representa.
- Separar a JavaScript transport HTTP, dibuix i controls en mòduls petits.
- Editar l'aposta proposada al navegador no cobra fitxes: només iniciar la ronda.
- Increment 3: bots de servidor amb saldos propis; política només amb mà pròpia i carta visible.

## Fonts de veritat i gestió de tasques
1. Llegir AGENTS.md, SPECIFICATIONS.md i TASKS.md abans de començar.
2. Identificar la primera tasca pendent amb dependències completades.
3. Marcar-la [/] i executar únicament aquesta tasca abans de verificar-la i registrar-la.
4. Escriure primer les proves dels criteris aplicables i després implementar.
5. Executar increments 1, 2 i 3 en ordre; no anticipar funcions de versions posteriors.
6. Verificar requisits i escenaris associats, més les regressions aplicables.
7. Les proves han d'emprar baralles i sessions controlades, sense alterar dades reals.
8. Distingir les proves pytest de les comprovacions manuals; no cal registrar-ne les sortides a TASKS.md.
9. Marcar [x] només després d'implementar i verificar; si no, conservar [/] i explicar el bloqueig.
10. Registrar un commit i push per tasca verificada, amb missatge descriptiu sense prefix. L'equip autoritza continuar amb la següent tasca; aturar-se si hi ha un bloqueig real.

## Límits
- No modificar SPECIFICATIONS.md ni AGENTS.md per fer encaixar el codi sense petició explícita.
- Si una contradicció bloqueja una tasca, exposar-la abans de triar una regla.
- No inventar funcionalitats, resultats de proves ni historial de Git.
- No fer commits ni push sense instrucció de l'usuari per a aquesta acció.
- No instal·lar dependències noves ni modificar l'amfitrió o altres carpetes.
- No incloure secrets, cookies, .env, dades personals ni PDFs docents al repositori públic.
- No exposar la baralla controlada de proves en cap endpoint ni control de producció.
- No enviar al navegador cartes ocultes ni la baralla restant.
- Limitar la configuració a requirements.txt i .devcontainer del projecte.
- Les proves automàtiques no substitueixen revisar Canvas, teclat i accessibilitat al navegador.
