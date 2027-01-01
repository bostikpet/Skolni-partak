"""APP-007 continuation on the same disposable emulator as book_upgrade.py."""
import io
import json
import subprocess
import time
import zipfile
from pathlib import Path
import android_picker as ui

assert ui.adb("shell","getprop","ro.kernel.qemu").strip()=="1"
assert ui.adb("shell","pm","list","packages",ui.pkg).strip()
# The preceding multi-grade test left a synthetic seventh-year catalogue active.
ui.restart()
ui.expect("7. ročník")
ui.adb("shell","svc","wifi","disable")
ui.adb("shell","svc","data","disable")
subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","testsrc2=size=320x180:rate=24",
    "-f","lavfi","-i","anullsrc=r=44100:cl=mono","-t","8","-c:v","libx264","-pix_fmt","yuv420p",
    "-c:a","aac","-b:a","80k","-movflags","+faststart","synthetic.mp4"],check=True)
mp4=Path("synthetic.mp4").read_bytes()
sha=ui.sha(mp4)
with zipfile.ZipFile("shared.zip") as old:
    math=json.loads(old.read("ucivo/mat.json"))["chapters"][0]
rows=[
    dict(subject="chemie",chapterId="a",id="video_a",version=1,title="Zkušební video A",
         path="videos/video_a.mp4",bytes=len(mp4),sha256=sha,durationMs=8000),
    dict(subject="chemie",chapterId="a",id="video_b",version=1,title="Zkušební video B",
         path="videos/video_b.mp4",bytes=len(mp4),sha256=sha,durationMs=8000),
    dict(subject="mat",chapterId=math["id"],id="video_math",version=1,title="Zkušební video M",
         path="videos/video_math.mp4",bytes=len(mp4),sha256=sha,durationMs=8000),
]
manifest=dict(format="skolni-partak-video",schema=1,program="necin",grade=7,videos=rows)
ui.writezip("synthetic-videos.zip",{v["path"]:mp4 for v in rows},manifest)
def install(name,expected):
    ui.send_file(name);ui.manager();ui.tap("Importovat učivo nebo učebnici");ui.select_file(name);ui.expect(expected)
install("synthetic-videos.zip","Import videí dokončen")
install("synthetic-videos.zip","Videa už jsou nainstalována")
bad=dict(manifest,grade=6)
ui.writezip("wrong-scope.zip",{v["path"]:mp4 for v in rows},bad)
install("wrong-scope.zip","Video nelze importovat")
badrows=[dict(rows[0],sha256="0"*64)]
ui.writezip("broken-video.zip",{rows[0]["path"]:mp4},dict(manifest,videos=badrows))
install("broken-video.zip","Video nelze importovat")

def open_chapter(subject,title):
    ui.restart();ui.tap("Vybrat předmět →");ui.tap(subject,partial=True);ui.tap(title)
    if "Učivo" in ui.texts(ui.nodes()):ui.tap("Učivo")
def play(title):
    ui.expect(title,"Přehrát / pozastavit","Zavřít video")
    ui.tap("Přehrát / pozastavit",scroll=False)
    time.sleep(2)
    ui.expect("Zavřít video")
    # Native VideoView is attached and error dialog did not replace it.
    assert "Video nelze přehrát" not in "\n".join(ui.texts(ui.nodes()))
    ui.tap("Zavřít video",scroll=False)

open_chapter("Chemie","Pokus a")
ui.tap("Obsah",partial=True);ui.tap("Střed a");ui.expect("Střed a")
ui.tap("Výuková videa (2)",partial=True);ui.tap("Zkušební video A")
play("Zkušební video A");ui.expect("Střed a")
ui.tap("Výuková videa (2)",partial=True);ui.tap("Zkušební video B")
ui.expect("Zavřít video")
ui.adb("shell","input","keyevent","4")
ui.expect("Střed a")
print("PASS native MP4 overlay, two video choices and unchanged reader position")
open_chapter("Matematika",math["title"])
ui.tap("Zkušební video M",partial=True)
play("Zkušební video M")
print("PASS video in non-structured lesson")
ui.export_zip("Exportovat pouze učivo","skolni-partak-ucivo-","video-shared.zip")
with zipfile.ZipFile("video-shared.zip") as z:
    assert not any(n.startswith("videos/") for n in z.namelist())
ui.export_zip("Vytvořit kompletní zálohu","skolni-partak-zaloha-","video-full.zip")
def verify_archive(filename):
    with zipfile.ZipFile(filename) as z:
        with zipfile.ZipFile(io.BytesIO(z.read("necin.6.zip"))) as six:
            assert not any(n.startswith("videos/") for n in six.namelist())
        with zipfile.ZipFile(io.BytesIO(z.read("necin.7.zip"))) as seven:
            m=json.loads(seven.read("videos/catalog.json"))
            assert len(m["videos"])==3
            assert seven.read("videos/objects/"+sha+".mp4")==mp4
            assert len([n for n in seven.namelist() if n.startswith("videos/objects/")])==1
            return json.loads(seven.read("nastaveni.json"))
before=verify_archive("video-full.zip")
# Full older archive restoration removes the optional media; restoring the newer
# archive reinstates exactly those videos and the same test history.
for name in ("restored.zip","video-full.zip"):
    ui.send_file(name);ui.backups();ui.tap("Obnovit úplnou zálohu")
    ui.select_file(name);ui.tap("Potvrdit nahrazení všech dat");ui.expect("Obnova úspěšná.")
    open_chapter("Chemie","Pokus a")
    visible="\n".join(ui.texts(ui.nodes()))
    assert ("Výuková videa (2)" in visible)==(name=="video-full.zip"),visible
ui.export_zip("Vytvořit kompletní zálohu","skolni-partak-zaloha-","video-restored.zip")
after=verify_archive("video-restored.zip")
# Reading anchors can change during above navigation; compare actual quiz history.
assert {k:v for k,v in before.items() if k.startswith(("u2.","u3."))}=={k:v for k,v in after.items() if k.startswith(("u2.","u3."))}
print("PASS video backup, deduplicated objects, old backup, restore, grade isolation and preserved quiz history")
