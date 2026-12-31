package cz.skolnipartak.prototyp;
import java.util.*;

public class PlanTopicsTest {
    static int checks;
    static List<String> fake(String s){
        switch(s.toLowerCase(Locale.ROOT)){
            case "test vocabulary 3c": return Arrays.asList("vocab-3c");
            case "stupňování": return Arrays.asList("adjectives");
            case "podstatná jména konkrétní a abstraktní": return Arrays.asList("nouns");
            case "vyjmenovaná slova": return Arrays.asList("diktaty");
            case "vocab 3a + b": return Arrays.asList("vocab-3a","vocab-3b");
            case "str. 15–17": return Arrays.asList("page");
            default:return Collections.emptyList();
        }
    }
    static void expect(String row,int missing,String... targets){
        PlanTopics.Result<String> r=PlanTopics.collect(row,PlanTopicsTest::fake,s->s);
        if(!r.targets.equals(Arrays.asList(targets))||r.unresolved.size()!=missing)
            throw new AssertionError(row+" : "+r.targets+" "+r.unresolved);
        checks++;
    }
    public static void main(String[] args){
        expect("TEST vocabulary 3C; stupňování",0,"vocab-3c","adjectives");
        expect("vyjmenovaná slova; podstatná jména konkrétní a abstraktní",0,"diktaty","nouns");
        expect("neznámé; stupňování",1,"adjectives");
        expect("stupňování; neznámé; stupňování",1,"adjectives");
        expect("neznámé",1);
        expect("vocab 3A + B",0,"vocab-3a","vocab-3b");
        expect("str. 15–17",0,"page");
        expect(";;  stupňování  ;\n",0,"adjectives");
        expect(" ",0);
        System.out.println("PASS "+checks+" multi-topic cases");
    }
}
