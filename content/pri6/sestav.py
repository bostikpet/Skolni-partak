"""python3 sestav.py Prirodopis-6-v9.zip Ucivo-6-0890.zip Prirodopis-6-v10.zip"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / 'media'))
from pri_export import digest, encode, require

# Číslo původního odstavce pro každý obrázek v pořadí bloků v9.
PLACEMENT = dict(zip(
    'zivot bunka genetika viry-bakterie prvoci zahavci plostenci hlistice clenovci hmyz rostliny rasy-mechy kapradiny nahosemenne houby lisejniky poznavani'.split(),
    '0 2 02 02 11 123 31 05 142 13121 01 42 312 41112 1133 44 01'.split(), strict=True))


def rows(name):
    return (ROOT / (name + '.txt')).read_text(encoding='utf8').splitlines()


def expand(book, lines, edits, questions, answers):
    cid = book['chapterId']
    old = {x['id']: x for x in book['blocks']}
    images = [x for x in old.values() if x['type'] == 'image']
    placement = list(zip(PLACEMENT[cid], images, strict=True))
    blocks = [old['uvod']]

    def add(key, kind, text):
        blocks.append(dict(id=key, type=kind, text=text))

    for line in lines:
        if line.startswith('#'):
            group, title = line[1:].split(' ', 1)
            add('tema_' + group, 'heading', title)
            for i in group:
                key = 'text_' + i
                text = old[key]['text']
                if ' — ' in text:
                    text = text.split(' — ', 1)[1]
                elif text.splitlines()[0].isupper():
                    text = text.split('\n', 1)[1]
                add(key, 'paragraph', edits.pop(cid + ' ' + i, text))
                blocks.extend(im for pos, im in placement if pos == i)
        elif line.startswith('='):
            add('pojem', 'definition', line[1:])
        elif line.startswith('+'):
            add('navic', 'extra', line[1:])
        elif line.startswith('!'):
            add('uvaha', 'heading', 'Zkus odpovědět')
            qid, = answers.keys() & questions.keys()
            add('otazka', 'paragraph', questions[qid])
            add('vysvetleni', 'paragraph', answers.pop(qid))
            add('zaver', 'heading', 'Shrnutí')
            add('shrnuti', 'summary', line[1:])
        else:
            add('vyklad_' + str(len(blocks)), 'paragraph', line)
    ids = {x['id'] for x in blocks}
    require(old.keys() <= ids and len(ids) == len(blocks) <= 250, cid)
    require({'pojem', 'navic', 'uvaha', 'shrnuti'} <= ids and
            sum(x['type'] == 'heading' for x in blocks) >= 5, cid)
    book['blocks'] = blocks


def build(previous, lessons, target):
    require(digest(previous.read_bytes()) == '6edd471b123919cfbf9357ad7c638d5d22c22f50ea7eff3d9f66d5dd45d8bdc8', 'v9')
    edits, answers = [dict(x.split('|', 1) for x in rows(k)) for k in ('upravy', 'uvahy')]
    sections = {}
    for name in ('zaklady', 'zivocichove', 'priroda'):
        for line in rows(name):
            if line.startswith('@'):
                cid = line[1:]
                require(cid not in sections, cid)
                sections[cid] = []
            elif line:
                sections[cid].append(line)
    require(sections.keys() == PLACEMENT.keys(), 'scope')
    with zipfile.ZipFile(lessons) as source:
        curriculum = json.loads(source.read('ucivo/pri.json'))
    with zipfile.ZipFile(previous) as source:
        files = {p: source.read(p) for p in source.namelist()}
    manifest = json.loads(files['manifest.json'])
    versions = {c['chapterId']: c for c in manifest['chapters']}
    entries = {e['path']: e for e in manifest['entries']}
    for c in curriculum['chapters']:
        cid = c['id']
        path = f'books/pri/{cid}.json'
        book = json.loads(files[path])
        questions = {q['id']: q['question'] for q in c['questions']}
        require(set(book['questionAudit']['questionIds']) == questions.keys(), cid)
        if cid in sections:
            expand(book, sections.pop(cid), edits, questions, answers)
        versions[cid]['contentVersion'] = book['version'] = 10
        files[path] = encode(book)
        entries[path].update(bytes=len(files[path]), sha256=digest(files[path]))
    require(not (sections or edits or answers), 'unused input')
    files['manifest.json'] = encode(manifest)
    from release_guard import check
    check(manifest, files.__getitem__)
    with zipfile.ZipFile(target, 'x') as out:
        for path, data in files.items():
            out.writestr(zipfile.ZipInfo(path), data, compress_type=zipfile.ZIP_DEFLATED)


if __name__ == '__main__':
    build(*map(Path, sys.argv[1:]))
