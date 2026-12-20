"""Use the same photographs for the bundled atlas and offline book updates."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).with_name("photos")
CREDITS = json.loads((ROOT / "credits.json").read_bytes())
VERSIONS = {"mekkysi": 4, "krouzkovci": 2}


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()


def update(book, read, write):
    cid = book["chapterId"]
    if book["subject"] != "pri" or book.get("version", 1) != VERSIONS[cid] - 1:
        raise ValueError(cid)
    book["version"] = VERSIONS[cid]
    count = 0
    for m in book["media"]:
        key = m["id"]
        path = f"books/media/{key}.webp"
        if path != m["path"]:
            raise ValueError(key)
        if key in CREDITS:
            raw = (ROOT / (key + ".webp")).read_bytes()
            m.update(CREDITS[key], kind="photo")
            count += 1
        else:
            raw = read(m)
        if sha256(raw).hexdigest() != m["sha256"]:
            raise ValueError(path)
        write(path, raw)
    if count != (3 if cid == "mekkysi" else 4):
        raise ValueError("unexpected photo count")
    book["coverMediaId"] = "photo_hlemyzd" if cid == "mekkysi" else "pri_krouzkovci_vnejsi_v1"
    write(f"books/pri/{cid}.json", encode(book))


def bundle(root):
    book = json.loads((root / "books/pri/mekkysi.json").read_bytes())
    update(book, lambda m: (root / m["path"]).read_bytes(),
           lambda path, raw: (root / path).write_bytes(raw))
    images = {m["id"]: m for m in book["media"]}
    path = root / "atlas/pack.json"
    pack = json.loads(path.read_bytes())
    pack["style"] = "photos"
    for m in pack["media"]:
        photo = images["photo_" + m["id"].split("_")[2]]
        for k in ("sha256", "source", "credit", "license", "licenseUrl", "changes"):
            m[k] = photo[k]
        m["description"] = photo["alt"] + ". " + m["description"]
        if photo["id"] == "photo_skeble":
            m["description"] = "Škeble rybničná. Vidíš dvě spojené lastury z vnitřní strany."
    for q in pack["chapters"][0]["questions"]:
        if q["id"] == "atlas_mekkysi_skeble_v1":
            q["explanation"] = "Škeble je sladkovodní mlž. Na snímku vidíš vnitřní strany dvou podlouhlých lastur."
    path.write_bytes(encode(pack))
    # Only the obsolete generated files in the temporary Android staging folder.
    for old in path.parent.glob("pri_mekkysi_*_01.webp"):
        old.unlink()


def offline(source, dest):
    files = {}
    with zipfile.ZipFile(source) as z:
        catalog = json.loads(z.read("books/catalog.json"))
        for cid, v in VERSIONS.items():
            ref = catalog["pri/" + cid]
            if ref["version"] != v - 1:
                raise ValueError(cid)
            raw = z.read("books/objects/" + ref["hash"])
            if sha256(raw).hexdigest() != ref["hash"]:
                raise ValueError(cid)
            update(json.loads(raw), lambda m: z.read("books/objects/" + m["sha256"]),
                   files.__setitem__)
    manifest = dict(format="skolni-partak-book", schema=2, grade=6, minReaderVersion="0.8.8.2",
        chapters=[dict(subject="pri", chapterId=k, contentVersion=v) for k, v in VERSIONS.items()],
        entries=[dict(path=k, bytes=len(v), sha256=sha256(v).hexdigest()) for k, v in files.items()])
    from release_guard import check
    check(manifest, files.__getitem__)
    with zipfile.ZipFile(dest, "x", compression=zipfile.ZIP_DEFLATED) as out:
        out.writestr("manifest.json", encode(manifest))
        for name, raw in files.items():
            out.writestr(name, raw)


if __name__ == "__main__":
    offline(*sys.argv[1:])
