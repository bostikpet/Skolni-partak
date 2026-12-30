package cz.skolnipartak.prototyp;
import java.nio.file.*;
import java.util.*;
public class SchoolTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    static String read(String path)throws Exception{return new String(Files.readAllBytes(Paths.get(path)),"UTF-8");}
    public static void main(String[] args)throws Exception{
        String card="<article class=\"item rocnik-plany-6-rocnik\"><h3>Týdenní plán 30.11. &#8211; 4.12. 2026</h3><a href=\"https://www.zsnecin.cz/wp-content/uploads/2026/11/14_6.docx.pdf\">PDF</a></article>";
        check(School.links(card).containsKey("necin-6-2026-2026-11-30"));
        check(School.links(card.replace("6-rocnik","7-rocnik")).isEmpty());
        check(School.links(card.replace("www.zsnecin.cz","www.zsnecin.cz.invalid")).isEmpty());
        check(School.links(card.replace("2026","2025")).isEmpty());
        check(School.document("7. ročník 14.12.–18.12.2026")==null);
        check(School.document("6. ročník 14.12.–19.12.2026")==null);
        check(School.document("6. ročník 28.12.–1.1.2027")!=null);
        check(School.links(card.replace("30.11.","29.11.").replace("4.12.","3.12.").replace("2026","2027"))
            .containsKey("necin-6-2027-2027-11-29"));
        check(School.document("6. ročník 30.12.–3.1.2031").id.equals("necin-6-2030-2030-12-30"));
        String raw="6. ročník 14.12.–18.12.2026 Pondělí 14.12. 1. Mat desetiminutovka Úterý 15.12. 1. Inf práce 2. Vo test – rodina Středa 16.12. 1. Čes čtení Čtvrtek 17.12. 1. Výt pomůcky: tuš Pátek 18.12. 1. Pří opakování";
        check(School.assessments(raw).contains("Úterý 15.12.2026 • Vo"));
        check(School.assessments(raw).split("\n").length==2);
        check(School.arrange(raw).contains("\nÚterý"));
        check(School.hints(raw).contains("tuš"));
        if(args.length>0){
            Map<String,String> links=School.links(read(args[0]));
            System.out.println("School links: "+links.size());check(links.size()==12);
            int[] counts={2,5,4,1};
            for(int i=0;i<4;i++){
                String text=read((13+i)+".txt");
                School.Week week=School.document(text);check(week!=null&&links.containsKey(week.id));
                String result=School.assessments(text);
                System.out.println(week.label+" "+result);
                check(result.split("\n").length==counts[i]);
                check(School.assessments(School.arrange(text)).equals(result));
            }
        }
        System.out.println("PASS grade, year, domain, week boundaries, subjects and tests");
    }
}
