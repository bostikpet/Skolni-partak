"""Create small synthetic grade-six input for the disposable Android test only."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

from bundled_curriculum import validate, SUBJECTS


def raw(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


source = Path("build-v086.sh").read_text()
match = re.search(r'private static final String U_PILOT\s*=\s*("(?:\\.|[^"\\])*");', source)
assert match, "missing bundled biology fixture"
biology = json.loads(match.group(1)).encode()
question = dict(id="seed", question="Kolik je jedna a jedna?", options=["Dvě", "Tři"],
                correct=0, difficulty=1, keywords=["test"], explanation="Jedna a jedna jsou dvě.")
chapter = dict(id="seed", title="Zkušební kapitola", keywords=["test"],
               lesson=["Pouze test instalace."], questions=[question])
files = {"ucivo/pri.json": biology}
for subject in SUBJECTS - {"pri"}:
    files["ucivo/" + subject + ".json"] = raw(
        dict(schema=2, grade=6, subject=subject, title="Test", version=1,
             source="Syntetická zkouška instalace", chapters=[chapter]))
# Add only fabricated practice questions to exercise the selection and fixed labels.
ces=json.loads(files["ucivo/ces.json"])
def spelling(group,count):
    return [dict(id="fixture-"+group+"-"+str(i),question="Cvičení "+group+" "+str(i),
        options=["ý","i","y","í"],correct=0,difficulty=1,keywords=["diktaty-"+group],
        explanation="Syntetická kontrola.") for i in range(count)]
ces["chapters"].append(dict(id="ces-diktaty",title="Diktáty",keywords=["diktáty"],
    lesson=["Test výběru."],questions=spelling("b",21)+spelling("l",2)))
files["ucivo/ces.json"]=raw(ces)
files["ucivo/vo.json"]=raw(dict(json.loads(files["ucivo/mat.json"]),subject="vo"))
catalog=dict(schema=1,grade=6,program="necin",version=2,subjects=[
    dict(id=code,title=title,hours=hours,aliases=[alias]) for code,title,hours,alias in
    [("ces","Český jazyk",5,"Čes"),("mat","Matematika",5,"Mat"),("ang","Anglický jazyk",3,"Ang"),
     ("dej","Dějepis",2,"Děj"),("pri","Přírodopis",2,"Pří"),("fyz","Fyzika",1,"Fyz"),
     ("zem","Zeměpis",1,"Zem"),("inf","Informatika",1,"Inf"),("vo","Výchova osobnosti",1,"Vo")]])
book = raw(dict(schema=1, grade=6, subject="mat", chapterId="seed", contentVersion=1,
                title="Zkušební kapitola", media=[],
                blocks=[dict(id="uvod", type="paragraph", text="Pouze test instalace.")]))
digest = hashlib.sha256(book).hexdigest()
files["books/objects/" + digest] = book
files["books/catalog.json"] = raw({"mat/seed": {"version": 1, "hash": digest}})
manifest = dict(format="skolni-partak-backup", schema=2, app="cz.skolnipartak.prototyp",
                appVersion="0.9.4", createdAt=0, mode="content", catalog=catalog, entries={
                    n: dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest()) for n, b in files.items()})
dest = Path("atlas-assets/default-curriculum.zip")
assert not dest.exists()
with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for name, value in files.items():
        z.writestr(name, value)
    z.writestr("manifest.json", raw(manifest))
validate(dest)
print("PASS synthetic default curriculum staged; no private data")
