"""Checked video integration after the 0.9.6 presentation layer."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def integrate(main):
    def edit(old, new):
        nonlocal main
        if main.count(old) != 1:
            raise ValueError(("video integration anchor", old, main.count(old)))
        main = main.replace(old, new)

    edit("    private Grade packageGrade(", (ROOT / "app/ui/Video.inc").read_text() + "    private Grade packageGrade(")
    edit('if("skolni-partak-book".equals(format))action=()->bookImportUri(uri);',
         'if(VideoPack.FORMAT.equals(format))action=()->importVideo(uri);\n                        else if("skolni-partak-book".equals(format))action=()->bookImportUri(uri);')
    edit("Učivo, otázky a učebnice. Typ souboru poznám automaticky.", "Učivo, otázky, učebnice a videa. Typ souboru poznám automaticky.")
    edit('if(bookOpen(id,c))return;base("chapter:"+id+":"+c.optString("id"));',
         'if(bookOpen(id,c))return;base("chapter:"+id+":"+c.optString("id"));videoLinks(panel,id,c.optString("id"));')
    edit('scroll.addView(body,new android.widget.ScrollView.LayoutParams(-1,-2));',
         'videoLinks(body,subject,cid);scroll.addView(body,new android.widget.ScrollView.LayoutParams(-1,-2));')
    # The first saved text anchor at zero must also show the optional poster above it.
    edit('scroll.scrollTo(0,v.getTop()+Math.round(v.getHeight()*fraction));',
         'scroll.scrollTo(0,i==0&&fraction==0?0:v.getTop()+Math.round(v.getHeight()*fraction));')
    edit('@Override protected void onPause(){', '@Override protected void onPause(){closeVideo();')
    # Only full backups include optional videos; use the existing journal and byte budget.
    edit('bookBackupAdd(z,entries,total);if(mode==B_FULL)bAdd',
         'bookBackupAdd(z,entries,total);if(mode==B_FULL){synchronized(VIDEO_LOCK){videos().backup(z,entries,total,B_TOTAL,B_MAX_ENTRIES);}}if(mode==B_FULL)bAdd')
    # Stream optional video entries, not through the small-object reader. All entries
    # still pass the original manifest comparison in bVerifyOne.
    match = re.findall(r'int limit;\s+if\(name\.equals\("manifest\.json"\)\)', main)
    if len(match)!=1: raise ValueError(('video backup anchor',len(match)))
    edit(match[0],
         '''if(VideoPack.backupPath(name)){
                    JSONObject item=VideoPack.zipDigest(z,e,null);
                    if((total+=item.getLong("bytes"))>B_TOTAL+1024*1024)throw new IOException("Záloha je příliš velká");
                    item.remove("crc");seen.put(name,item);continue;
                }
                int limit;
                if(name.equals("manifest.json"))''')
    edit('bookBackupVerify(input,manifest,seen);',
         '''bookBackupVerify(input,manifest,seen);
        try(java.util.zip.ZipFile videoZip=new java.util.zip.ZipFile(input)){
            videos().verifyBackup(videoZip,seen,mode.equals("full"));
        }''')
    edit('bookBackupApply(z,entries,full);if(full)bSetPrefs(prefs);',
         'bookBackupApply(z,entries,full);if(full){synchronized(VIDEO_LOCK){videos().restore(z,entries,true,this::verifyVideo);}}if(full)bSetPrefs(prefs);')
    return main
