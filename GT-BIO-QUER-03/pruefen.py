"""GT-BIO-QUER-03. Berechnung ohne Netz, Vergleich mit dem Erstlauf erst am Ende."""
import csv
import json
import re
from itertools import combinations
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).resolve().parent


def read_rows(name, delimiter=','):
    with (ROOT / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rank(model, docs, queries, bonus=None):
    ref = model.fit_transform(docs)
    scores = (model.transform(queries) @ ref.T).toarray()
    if bonus is not None:
        scores += bonus
    return np.argsort(-scores, axis=1, kind='stable')


def two_names(question, patterns):
    spans = []
    for pattern in sorted(patterns, key=lambda p: len(p.pattern), reverse=True):
        for match in pattern.finditer(question):
            a, b = match.span()
            if not any(a < end and b > start for start, end in spans):
                spans.append((a, b))
    return len(spans) == 2


def main():
    data = json.loads((ROOT / 'fragen.json').read_text(encoding='utf-8'))
    names, aliases = data['faecher'], data['umschreibungen']
    docs = sorted(read_rows('merkmale.tsv', '\t'), key=lambda r: int(r['Zeile']))
    numbers = np.array([int(r['Zeile']) for r in docs])
    pairs = [(int(r['Links']), int(r['Rechts'])) for r in docs]
    require(len(names) == len(aliases) == 27, 'Fachliste')
    require(len(docs) == len(set(numbers)) == 351, 'Zeilen')
    require({tuple(sorted(p)) for p in pairs} == set(combinations(range(27), 2)), 'Paare')
    titles = [f'{names[x]} ↔ {names[y]}' for x, y in pairs]
    patterns = [re.compile(r'(?<!\w)' + re.escape(n) + r'(?!\w)', re.I) for n in names]
    index = np.array([[k in p for p in pairs] for k in range(27)], dtype=np.int8)
    forms = [('beide', names, names), ('erstes', names, aliases),
             ('zweites', aliases, names), ('keines', aliases, aliases)]
    cases = [(label, left[x], right[y]) for label, left, right in forms for x, y in pairs]
    gold = np.tile(np.arange(len(pairs)), len(forms))
    split = TfidfVectorizer().build_analyzer()

    def evaluate(questions):
        require(len(set(questions)) == 1404, 'Fragen')
        tokens = [' '.join(data['woerter'].get(w, 'unbekannt') for w in split(q))
                  for q in questions]
        full = [r['Wortkennungen'] for r in docs]
        hits = np.array([[bool(p.search(q)) for p in patterns] for q in questions], dtype=np.int8)
        a = rank(TfidfVectorizer(), full, tokens)
        b = rank(TfidfVectorizer(), full, tokens, hits @ index)
        c = rank(TfidfVectorizer(), titles, questions)
        mask = np.array([two_names(q, patterns) for q in questions])
        d = np.where(mask[:, None], c, a)
        return a, b, c, d

    original = evaluate([f'Was verbindet {x} mit {y}?' for _, x, y in cases])
    reverse = evaluate([f'Welchen Bezug gibt es zwischen {y} und {x}?' for _, x, y in cases])
    ranks = [np.argmax(order == gold[:, None], axis=1) + 1 for order in original]
    expected = read_rows('soll.csv')
    require(len(expected) == len(cases), 'Sollumfang')
    for j, (label, _, _) in enumerate(cases):
        values = [numbers[gold[j]], label, *(r[j] for r in ranks[:3]),
                  *(numbers[m[j, 0]] for m in (original[3], reverse[0], reverse[3]))]
        require(list(map(str, values)) == list(expected[j].values()), f'Abweichung Fall {j+1}')
    for k, r in zip('ABCD', ranks):
        print(k, 'Platz 1:', sum(r == 1), 'Top 3:', sum(r <= 3))
    print('Umgestellt A/D:', *(sum(reverse[i][:, 0] == gold) for i in [0, 3]))
    require([int(sum(r <= 3)) for r in ranks] == [792, 840, 434, 838], 'Top 3')
    print('Alle 1.404 Sollzeilen stimmen überein.')


if __name__ == '__main__':
    main()
