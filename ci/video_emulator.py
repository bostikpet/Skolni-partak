"""APP-007 continuation on the same disposable emulator as book_upgrade.py."""
import io
import json
import base64
import zlib
import time
import zipfile
import android_picker as ui

assert ui.adb("shell","getprop","ro.kernel.qemu").strip()=="1"
assert ui.adb("shell","pm","list","packages",ui.pkg).strip()
# The preceding multi-grade test left a synthetic seventh-year catalogue active.
ui.restart()
ui.expect("7. ročník")
ui.adb("shell","svc","wifi","disable")
ui.adb("shell","svc","data","disable")
# Self-contained 8-second H.264/AAC MP4 (160x96, green frame, silent audio).
# Generated locally with ffmpeg; compressed only to keep the fixture small.
# No runtime ffmpeg or network dependency on the Android runner.
mp4=zlib.decompress(base64.b85decode(
    b"c-rllZEzb$8OK+$<b))E+r*Ns7yHttZxG9OlB3wBN1Y~VoYK(HG=Y>9`E<9kgzt3cyYpLlGqeSUVW2Rb4r9YmVE9ld!!Qh#"
    b"GKFzV2bg|<^3s7$OG$?*q0lJ|bRc}e{8yIh$F^ju8Mpa>HTp?=|Jz;d?sNO>^N2Af75o{e<k=QuK_<RITAS1r%jr`XyZ9x`"
    b"wkH{5rZrhK*os%npBU>NVgV-J%df!7TC1;z*t)M4#=_V8t~Q498Go$un=Na5>t5T<EBW1f!ARwD4>x=d-wAGd{&I_Izm>M3"
    b"M=YbHp&(ht>bc9PGs{jsTDj;c8m3#jGg&e?t$7O9_OMnqOfKq#EUQ#5ps;Jws&q<+xyM+#moQvjAk)|};hNG?In?9%c@yOa"
    b"J>N4(o%@8*8Z3pF_y`-u_i(L7`wgg{RZ_}8N|6=GEaj)u**?;uV{s9my{L6CaP7jj#b;S`6yHy6%Pt%eCJBj;k*kO2X9Fx;"
    b"eC+l|e~RjDj^;Vl0SI>GeYd*0t-r2y?D>_IuMHIT2#NA8Oo-}&1T=k>RwZyZ?%hTPjDCVY6pID6Z*n0B+~xVYy=;%21B^ws"
    b"fJ?z3I0^9ZMm`3<3?2k{E+T(nEZPcogMM%VycgUFuxFzWfM0^=@%Z3j>4<|Ycn2tg+rb?84tN}#W2`d>IsqQ)&Km(XROg4m"
    b"=fJnYW8gW)Vi;;H3ew;xz^00Q2;2j{1@K(Q{s8{NSiBuz>&K6PJeUD@gKvT#gJ;2cJhnSQ3LFMlhr|^4Ecgb1&q(|p{FAZd"
    b"B>-!bycuBKk{<<M0^b9_0xvSw6$aS+UHidJ0G_(*4)8_rUGNJaJTbgvcNf?Pj)PHbg(ueWq`^9#G!SUsgRkRBL)ErBjy3kA"
    b"_a9>6f>h6wdiF$_);xi0W7(5#KVS8vZJxEF(^ud{w?9<%q90u4Maww$v^CQXu(s+@#VgA_qvEJqW@l$F!#alW9UW?~-24Ct"
    b"-x-DyzIf}Y=U6LBf#6D4xKu|h2XTd{6F6OUh4|$lM%wZ?aev2Gxj@lps9FwHO)JV_qPG%#3(;Rk^le1nPV^l_e*@9qNc1+M"
    b"UqtksMBhd9cA`g!9wmAQ(PKo96FounB+<KxE)jh<(JvwT9-?1H^vj8U1<|i0`c*`KGtu`Fy@%*2qRT{Ah@K{ThUoi<o+bKz"
    b"qW2ShfarrnznbVO(cen+Ylwb;=+_ecAkhyI{W_u_A^I@Uj}rZQqQ8yk$B6!RqTfjL<3zuS=qHGNGto~H{hdUA7tv1>{T8CX"
    b"o9JhV{vM*|h(1DeZCMY$e`UxLxTU%$LYr)|$^Rvr`~NjTq>C@7Ch*BSarU?W3t<Ril?cw}2txG;{B{JPdIX_*1fhBaL1_e`"
    b"dIX_*6!A?IXL}T9Ule{nIsxtiUk8tX-+`A9z92s8K>W~wv$Nxj$acY}z*oTncnbU-smJR9#?XoLwiD+-=Q#Kz_zFN8+xZ0e"
    b"8$uw&WHH1nF`U;ioM$o2A@&J?G$Hm7K$;Lknh-}!7e~w!e+$5Q7)P2AN16~vnh^g!K$;ML0ihGlr3BK11Y(2)&d>zXgTzO`"
    b"7XZ?Z#LvN>5mw>6N+Nzq;(SlyY)j(YN`4014}Jum0sltoff%q0@lO}xgRWb_H25_58h98y4gP`93^8Q)RZD3>H_p>;5yHp3"
    b"QO6L6q-&dIHKq+z{&z@t`BCvlLhVkVdRkUa)Ct2Er|M~o`?XkoH%%OnY`B`^m^69VTUyFa_T1;&b|pE`Dvc{a{ten>A*-bJ"
    b"rxaO)U0Vw-=ZJs{7AidxWGntEVL^Eaa|wE_;l)M!>BG<e;EzuZKXA|9-%3wj`r=>3pD0p~q}wi+6cpWzBKJ!fg)0Mv0o)i)"
    b"p+fJm<A;y*^hpO!9Yjro>$q{yc4kao@TIgYXL{0dIs>uj`_5o*@6^;(O8l*4n_4+#yQ970S5igaGEv8N{E}Vv1|?m~Yq}~+"
    b"NP5(?WbnLc>tm`i*ptCq(#o1S<8f7<RtABhNETO%d|L7*@+f5`$D2_V@tJcCHJy^>K{>TwmaNh=H*%s+(IV$+<x#FGSxGOt"
    b"wx#9JRFQm_n`X&FseiiP(0vR-AGh#naLu^QE^{@l?8Pq@G|$gD-dM>&)oKUhPR=eAJnpMl5Wnc6g{NjD)3(R7A}(?@O_4ma"
    b"r1ND#mdbABH}sOF`C=TUvd>*pLnY{WbHdeTa=L9fT4h97BxJ*-GP*!TR}*y#u4Zx3)f6v{7JUb$F+PLaYI<L-m_wSWDrw2n"
    b"d70}IzS<{Cl@7$JxZEp>HP>@5k66u!YgKm(l7*a)i;>|%O=nWFG%m)Y%Bd`hj_A1Ztxc=h0Teu+J8GX)a<I;@s;Z>$TiQ5`"
    b"sHD;|n-!rq|M(pt@AKDP$+jK+2@AaG{8@JSxhra~TPJ?=zu(h=4rvQTJn{$T`nR6zS7+<o+j3xT=%SxF?^`R6td^H=&DL*m"
    b"Z{rpVjc=W;+u1y8*kWF)-(sk7i^g-AuRoXh#&elpsNdpj<0&?t%Uu1r%r&0NTDvr`$vSpv-X`nVrGZV>u}kwdS;sC7Y_g7B"
    b"nzzXX-Yd=9WJC8#^ETPgz0$l*F7RGy-X<HmSDLrUhVGT-ZSrdEmAb**tK!f$bn`TCqz&CX%^T?gZ=Toq@NcW{(5@MH_=VLi"
    b"{tJ7R!SV"
))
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
    # The card itself starts playback, not a second play confirmation.
    ui.expect(title,"Přehrát / pozastavit","Zavřít video")
    time.sleep(2)
    ui.expect("Zavřít video")
    assert "Video nelze přehrát" not in "\n".join(ui.texts(ui.nodes()))
    ui.tap("Zavřít video",scroll=False)
def start_of(key):
    ui.tap("Obsah",partial=True)
    ui.tap("Začátek "+key)
    ui.expect("Začátek "+key)
def cards():
    return [n for n in ui.nodes() if n.get("content-desc","").startswith("Přehrát video: ")]
def swipe_strip():
    import re
    ns=ui.nodes()
    strip=next(n for n in ns if n.get("class")=="android.widget.HorizontalScrollView")
    a,b,c,d=map(int,re.findall(r"\d+",strip.get("bounds","")))
    ui.adb("shell","input","swipe",str(c-15),str((b+d)//2),str(a+15),str((b+d)//2),"450")
    time.sleep(.5)

open_chapter("Chemie","Pokus a")
start_of("a")
ui.snap("video-posters")
assert any("Zkušební video A" in n.get("content-desc","") for n in cards())
ui.tap("Přehrát video: Zkušební video A",scroll=False)
play("Zkušební video A")
ui.expect("Začátek a")
swipe_strip()
ui.tap("Přehrát video: Zkušební video B",scroll=False)
ui.expect("Zavřít video")
ui.adb("shell","input","keyevent","4")
# Native controls may consume the first Back; the next closes the dialog.
if "Zavřít video" in ui.texts(ui.nodes()):ui.adb("shell","input","keyevent","4")
ui.expect("Začátek a")
ui.tap("Obsah",partial=True);ui.tap("Střed a");ui.expect("Střed a")
assert not cards(), "Video cards should scroll away with the lesson"
open_chapter("Chemie","Pokus b")
start_of("b")
assert not cards(),"Chapter without video must contain no video card"
print("PASS MP4 overlay, scrolling posters, no empty panel and reader position")
open_chapter("Matematika",math["title"])
ui.tap("Přehrát video: Zkušební video M",scroll=False)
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
    start_of("a")
    assert bool(cards())==(name=="video-full.zip"),name
ui.export_zip("Vytvořit kompletní zálohu","skolni-partak-zaloha-","video-restored.zip")
after=verify_archive("video-restored.zip")
# Reading anchors can change during above navigation; compare actual quiz history.
assert {k:v for k,v in before.items() if k.startswith(("u2.","u3."))}=={k:v for k,v in after.items() if k.startswith(("u2.","u3."))}
print("PASS video backup, deduplicated objects, old backup, restore, grade isolation and preserved quiz history")

