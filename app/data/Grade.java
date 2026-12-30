package cz.skolnipartak.prototyp;

import java.util.*;
import org.json.*;
import static cz.skolnipartak.prototyp.JsonValues.*;

/** Stable curriculum/grade identity. Never put a display name in a path. */
final class Grade {
    static final Grade SIX = new Grade("necin",6,1,Lessons.SUBJECTS);
    final String program,key;
    final int number,version;
    final String[][] subjects;
    final int[] order;
    final Map<String,String> labels=new LinkedHashMap<>();
    String[][] labels(){
        if(this==SIX)return null;
        String[][] result=new String[labels.size()][2];
        int i=0;
        for(Map.Entry<String,String> e:labels.entrySet())result[i++]=new String[]{e.getKey(),e.getValue()};
        return result;
    }
    private Grade(String program,int number,int version,String[][] subjects){
        this.program=program;this.number=number;this.version=version;
        key=program+"."+number;
        this.subjects=subjects;
        order=new int[subjects.length];
        for(int i=0;i<order.length;i++)order[i]=i;
        if(subjects==Lessons.SUBJECTS){order[4]=5;order[5]=4;}
    }
    boolean legacy(){return key.equals(SIX.key);}
    String label(){return number+". třída"+("necin".equals(program)?"":" • "+program);}
    String title(String id){
        for(String[] row:subjects)if(row[0].equals(id))return row[1];
        return null;
    }
    static Grade parse(JSONObject m)throws JSONException{
        if(integer(m,"schema")!=1)throw new JSONException("Verze katalogu");
        String program=Lessons.uId(m.get("program"));
        int grade=integer(m,"grade"),version=integer(m,"version");
        JSONArray list=m.getJSONArray("subjects");
        if(program.length()>40||grade<1||grade>9||version<1||list.length()<1||list.length()>50)
            throw new JSONException("Neplatný katalog");
        String[][] rows=new String[list.length()][3];
        Set<String> ids=new HashSet<>();
        for(int i=0;i<rows.length;i++){
            JSONObject row=list.getJSONObject(i);
            String id=Lessons.uId(row.get("id"));
            if(!ids.add(id)||Lessons.ATLAS_SUBJECT.equals(id)||id.length()>40)
                throw new JSONException("Kolize předmětů");
            rows[i]=new String[]{id,checked(row.get("title"),100),Integer.toString(integer(row,"hours"))};
        }
        Grade g=new Grade(program,grade,version,rows);
        Set<String> normalized=new HashSet<>();
        for(int i=0;i<rows.length;i++){
            JSONArray aliases=list.getJSONObject(i).optJSONArray("aliases");
            if(aliases==null)continue;
            if(aliases.length()>8)throw new JSONException("Příliš mnoho zkratek");
            for(int j=0;j<aliases.length();j++){
                String label=checked(aliases.get(j),24);
                String key=WeekLinks.clean(label).trim();
                if(key.isEmpty()||!normalized.add(key))throw new JSONException("Nejednoznačná zkratka");
                g.labels.put(label,rows[i][0]);
            }
        }
        if(g.legacy()&&version==1){
            if(!Arrays.deepEquals(rows,SIX.subjects)||!g.labels.isEmpty())throw new JSONException("Kolize katalogu šesté třídy");
            return SIX;
        }
        return g;
    }
    JSONObject json()throws JSONException{
        JSONArray list=new JSONArray();
        for(String[] row:subjects){
            JSONObject item=new JSONObject().put("id",row[0]).put("title",row[1]).put("hours",Integer.parseInt(row[2]));
            JSONArray aliases=new JSONArray();
            for(String label:labels.keySet())if(row[0].equals(labels.get(label)))aliases.put(label);
            if(aliases.length()>0)item.put("aliases",aliases);
            list.put(item);
        }
        return new JSONObject().put("schema",1).put("program",program).put("grade",number)
                .put("version",version).put("subjects",list);
    }
    void checkUpdate(Grade old)throws JSONException{
        if(old==null)return;
        if(!key.equals(old.key)||version<old.version||
           (version==old.version&&(!Arrays.deepEquals(subjects,old.subjects)||!labels.equals(old.labels))))
            throw new JSONException("Konflikt verze katalogu");
        for(String[] row:old.subjects)if(title(row[0])==null)
            throw new JSONException("Aktualizace by skryla předmět "+row[0]);
    }
    static Map<String,Grade> registry(String raw)throws JSONException{
        Map<String,Grade> grades=new LinkedHashMap<>();
        JSONArray list=new JSONArray(raw);
        for(int i=0;i<list.length();i++){
            Grade g=parse(list.getJSONObject(i));
            if(grades.put(g.key,g)!=null)throw new JSONException("Duplicitní ročník");
        }
        if(!grades.containsKey(SIX.key))grades.put(SIX.key,SIX);
        return grades;
    }
}
