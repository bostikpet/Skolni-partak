"""Merge original lessons into an offline subject export. Never edit the input."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import zipfile

ROOT = Path(__file__).parent


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def load(path):
    if not zipfile.is_zipfile(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))
    with zipfile.ZipFile(path) as z:
        key = "ucivo/ces.json"
        check(z.namelist().count(key) == z.namelist().count("manifest.json") == 1, "paths")
        check(max(z.getinfo(k).file_size for k in (key, "manifest.json")) <= 16777216, "limit")
        data = z.read(key)
        info = json.loads(z.read("manifest.json"))["entries"][key]
        check(hashlib.sha256(data).hexdigest() == info["sha256"], "checksum")
        return json.loads(data)


def add(c, level, prompt, answer, wrong, why):
    key = "cj6v2-" + c["id"] + "-" + hashlib.sha256(prompt.encode()).hexdigest()[:12]
    options = [answer, *wrong]
    random.Random(key).shuffle(options)
    c["questions"].append(dict(id=key, question=prompt, options=options,
        correct=options.index(answer), explanation=why, difficulty=level, keywords=c["keywords"][:3]))


def enrich(c):
    for q in c["questions"]:
        e = q["explanation"]
        for n, word in enumerate(["slabiku", "slabiky", "slabiky", "slabiky"], 1):
            e = e.replace(f"má {n} slabik.", f"má {n} {word}.")
        for a,b in (("řadová","řadovou"),("druhová","druhovou"),("násobná","násobnou")):
            e = e.replace("číslovku "+a+";", "číslovku "+b+";")
        q["explanation"] = e.replace(" v 4. pádě", " ve 4. pádě").replace(" v 2. pádě"," ve 2. pádě")


def build(pack):
    check(tuple(pack[k] for k in ("schema","grade","subject","version")) == (2,6,"ces",1), "expected grade 6 v1")
    old = {c["id"]: c for c in pack["chapters"]}
    check(len(old)==len(pack["chapters"])==13 and sum(len(c["questions"]) for c in old.values())==1000, "source")
    anchors = {q["id"]: (c["id"],q["question"],q["options"],q["correct"]) for c in old.values() for q in c["questions"]}
    result=[]
    for section in (ROOT/"lessons.txt").read_text().strip().split("## ")[1:]:
        header,*rows=section.strip().splitlines()
        cid,title,terms=header.split("|")
        if cid in old:
            c=old.pop(cid)
            enrich(c)
            if title:
                c["title"]=title
            if terms:
                c["keywords"]=[term.strip() for term in terms.split(",")]
        else:
            c=dict(id=cid,title=title,keywords=[term.strip() for term in terms.split(",")],lesson=[],questions=[])
        for row in rows:
            if not row:
                continue
            if row.startswith("@"):
                template,*choices=row[1:].split("|")
            elif row[0] in "123" and row[1]=="|":
                level,prompt,right,a,b,why=row.split("|")
                add(c,int(level),prompt,right,[a,b],why)
            elif row[0] in "123" and row[1] in "abc":
                example,why=row[3:].split("|")
                ix="abc".index(row[1])
                add(c,int(row[0]),template.replace("_",example),choices[ix],choices[:ix]+choices[ix+1:],why)
            else:
                check("|" not in row,row)
                c["lesson"].append(row.replace(r"\n", "\n"))
        result.append(c)
    check(not old and len(anchors)==1000, "legacy coverage")
    ids=set()
    stems=set()
    check(len(result)==len(set(c["id"] for c in result)), "duplicate chapter")
    for c in result:
        qs=c["questions"]
        check(len(qs)>=10 and {q["difficulty"] for q in qs}=={1,2,3}, c["id"])
        check(len(" ".join(c["lesson"]).split())>=100,c["id"]+" short")
        for q in qs:
            k=q["id"]
            check(len({o.strip().lower() for o in q["options"]}) == len(q["options"]),k)
            stem=" ".join(q["question"].lower().split())
            check(k not in ids and stem not in stems,k)
            ids.add(k)
            stems.add(stem)
            if k in anchors:
                check(anchors.pop(k)==(c["id"],q["question"],q["options"],q["correct"]),k)
    check(not anchors,"lost questions")
    chapters = {c["id"]: c for c in result}
    for line in (ROOT / "pages.txt").read_text(encoding="utf-8").splitlines():
        pages, cid, detail = line.split(" ", 2)
        book = "Čítanka 6 (Fraus)" if cid in ("citba", "literatura") else "Český jazyk 6 (SPN)"
        chapters[cid]["lesson"].append(f"{book}, s. {pages.replace('-', '–')} • {detail}")
    pack.update(version=3,chapters=result,title="Český jazyk 6 – jazyk, sloh a literatura",
        source="Český jazyk 6 (SPN 2006, ISBN 80-7235-331-4) a Čítanka 6 (Fraus 2003, ISBN 80-7238-248-9). Rozsahy odvozeny ze začátků oddílů. ŠVP ZŠ Nečín, Škola pro všechny (2020), s. 121–123, a vybrané týdenní plány. Vlastní výklady, ukázky a cvičení. Nejde o zadání školních písemek. U ústních a písemných úkolů použij sešit.")
    return pack


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    result=build(load(args.source))
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
