from html.parser import HTMLParser


class _RecullPanell(HTMLParser):
    def __init__(self, id_objectiu):
        super().__init__()
        self._id = id_objectiu
        self._dins = False
        self._profunditat = 0
        self._texts = []
        self.atributs = {}

    def handle_starttag(self, tag, attrs):
        opcions = dict(attrs)
        if tag == "dialog" and opcions.get("id") == self._id:
            self._dins = True
            self._profunditat = 1
            self.atributs = opcions
            return
        if self._dins and tag == "dialog":
            self._profunditat += 1

    def handle_endtag(self, tag):
        if self._dins and tag == "dialog":
            self._profunditat -= 1
            if self._profunditat == 0:
                self._dins = False

    def handle_data(self, data):
        if self._dins:
            self._texts.append(data)

    def text(self):
        return " ".join(" ".join(self._texts).split())


def _llegir_panell(client):
    html = client.get("/").get_data(as_text=True)
    parser = _RecullPanell("dialeg-regles")
    parser.feed(html)
    return parser


def test_el_panell_de_regles_es_accessible_i_connectat(client):
    parser = _llegir_panell(client)
    html = client.get("/").get_data(as_text=True)

    assert parser.atributs, "no s'ha trobat el dialeg de regles"
    assert parser.atributs.get("aria-labelledby") == "titol-regles"
    assert 'id="titol-regles"' in html
    assert 'id="boto-regles"' in html
    assert 'aria-expanded="false"' in html
    assert 'aria-controls="dialeg-regles"' in html
    assert 'id="boto-tancar-regles"' in html
    assert "Tancar" in parser.text()


def test_el_panell_descriu_les_regles_vigents_de_la_v1(client):
    text = _llegir_panell(client).text()

    assert "Objectiu" in text
    assert "52 cartes" in text
    assert "as val 1 o 11" in text
    assert "menys de 17" in text
    assert "17 o més" in text
    assert "passes de 21" in text
    assert "empaten" in text


def test_el_panell_descriu_apostes_i_pagaments_de_v2(client):
    text = _llegir_panell(client).text().lower()

    assert "aposta mínima és de 10" in text
    assert "3:2" in text
    assert "dos naturals empaten" in text
    assert "retorn brut menys l'aposta" in text
