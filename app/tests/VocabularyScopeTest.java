package cz.skolnipartak.prototyp;
import java.util.*;
public class VocabularyScopeTest {
    static Set<String> groups(String... x){ return new LinkedHashSet<>(Arrays.asList(x)); }
    static final Set<String> S=groups("INTRO","INTROB","3A","3D","5A","5B","5C","5D","6A","6B","6D","6R");
    static final Map<Integer,Set<String>> P=new HashMap<>();
    static int checks=0;
    static void expect(String text,VocabularyScope.Status status,String... values){
        VocabularyScope.Result r=VocabularyScope.resolve(text,S,P);
        if(r.status!=status||!r.groups.equals(groups(values)))throw new AssertionError(text+": "+r.status+" "+r.groups);
        checks++;
    }
    public static void main(String[] args){
        P.put(6,groups("INTROB")); P.put(36,groups("3A")); P.put(74,groups("6A"));P.put(76,groups("6B"));P.put(62,groups("5A"));
        expect("10 min TEST - vocabulary 3A, procvičování stupňování",VocabularyScope.Status.EXACT,"3A");
        expect("vocabulary str. 6A",VocabularyScope.Status.EXACT,"6A");
        expect("Vocab strana 74",VocabularyScope.Status.EXACT,"6A");
        expect("SLOVÍČKA 5A + 5B",VocabularyScope.Status.EXACT,"5A","5B");
        expect("vocab 5A + B",VocabularyScope.Status.EXACT,"5A","5B");
        expect("Vocabulary Unit 5",VocabularyScope.Status.EXACT,"5A","5B","5C","5D");
        expect("Vocabulary Unit 6",VocabularyScope.Status.UNAVAILABLE);
        expect("vocabulary 6C",VocabularyScope.Status.UNAVAILABLE);
        expect("Vocabulary str. 99",VocabularyScope.Status.UNAVAILABLE);
        expect("Vocabulary 6A str. 76",VocabularyScope.Status.CHOOSE);
        expect("Vocabulary 5A str. 62",VocabularyScope.Status.EXACT,"5A");
        expect("Vocabulary",VocabularyScope.Status.CHOOSE);
        expect("Ang str. 74",VocabularyScope.Status.NOT_VOCABULARY);
        expect("Vocabulary Unit 6 Revision",VocabularyScope.Status.EXACT,"6R");
        expect("Vocabulary Introduction B",VocabularyScope.Status.EXACT,"INTROB");
        expect("Vocabulary pages 74–76",VocabularyScope.Status.UNAVAILABLE);
        expect("Vocabulary str. 6",VocabularyScope.Status.EXACT,"INTROB");
        expect("Vocabulary 3A + 3B",VocabularyScope.Status.UNAVAILABLE);
        expect("Vocabulary 6A + 7B",VocabularyScope.Status.UNAVAILABLE);
        expect("Vocabulary Unit 7",VocabularyScope.Status.UNAVAILABLE);
        System.out.println("PASS "+checks+" vocabulary scope cases");
    }
}
