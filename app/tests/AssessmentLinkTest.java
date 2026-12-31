package cz.skolnipartak.prototyp;
import java.util.*;

public class AssessmentLinkTest {
    public static void main(String[] args){
        WeekLinks a=AssessmentLink.parse("ČTVRTEK 8.1. • Ang • TEST vocabulary 3C; stupňování",Grade.SIX);
        assert a!=null&&a.subject.equals("ang")&&a.raw.equals("TEST vocabulary 3C; stupňování");
        assert PlanTopics.collect(a.raw,part->Collections.singletonList(part),part->part).targets.size()==2;
        assert AssessmentLink.parse("PÁTEK • Fyz • test hustota",Grade.SIX).subject.equals("fyz");
        assert AssessmentLink.parse("PÁTEK • Český jazyk • diktát",Grade.SIX).subject.equals("ces");
        assert AssessmentLink.parse("PÁTEK • neznámý • test",Grade.SIX)==null;
        assert AssessmentLink.parse("PÁTEK • Ang",Grade.SIX)==null;
        System.out.println("PASS assessment subject and independent topics");
    }
}
