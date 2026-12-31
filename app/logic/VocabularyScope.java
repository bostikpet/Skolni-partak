package cz.skolnipartak.prototyp;

import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;

/** Resolves only explicit vocabulary references; real entries stay in private content. */
final class VocabularyScope {
    enum Status { NOT_VOCABULARY, CHOOSE, EXACT, PARTIAL, UNAVAILABLE }
    static final class Result {
        final Status status;
        final Set<String> groups;
        Result(Status status, Collection<String> groups) {
            this.status=status;
            this.groups=Collections.unmodifiableSet(new LinkedHashSet<>(groups));
        }
    }
    private static final Pattern CUE=Pattern.compile("\\b(?:vocabulary|vocab|vocabular(?:y)?|slovicka|slovni zasoba)\\b");
    private static final Pattern GROUP=Pattern.compile("(?<![a-z0-9])([0-9]{1,2})\\s*([a-d])\\b");
    private static final Pattern UNIT=Pattern.compile("\\b(?:unit|lekce|lekci)\\s*([0-9]{1,2})\\b(?!\\s*[a-d]\\b)");
    private static final Pattern PAGE=Pattern.compile("\\b(?:str(?:ana|any|an|\u002e)?|page(?:s)?|pg\\.?|p\\.)\\s*(\\d{1,3})(?:\\s*[-–—]\\s*(\\d{1,3}))?");
    private static final Pattern INTRO=Pattern.compile("\\b(?:introduction|uvod)\\b(?:\\s*([ab])\\b)?");
    private static final Pattern REVISION=Pattern.compile("\\b(?:revision|opakovani)\\b");
    private static final Pattern FOLLOWING_GROUP=Pattern.compile("^\\s*(?:[+,/;&]|a|and)\\s*([a-d])\\b");
    static String normalized(String text) {
        return Normalizer.normalize(text==null?"":text,Normalizer.Form.NFD)
                .replaceAll("\\p{M}+","").toLowerCase(Locale.ROOT).replaceAll("\\s+"," ").trim();
    }
    private static Result result(Status s,Collection<String> g){return new Result(s,g);}
    private static Result empty(Status s){return result(s,Collections.emptySet());}
    /**
     * group IDs are 1A..6D, 1R..6R, INTRO or INTROB.
     * Exact groups contain only confirmed school vocabulary. A page may cover more
     * than one group; it must not be interpreted as a nearby approximate page.
     * Caller still scopes subject, grade and edition before calling.
     */
    static Result resolve(String text,Set<String> exactGroups,Map<Integer,Set<String>> exactPages) {
        return resolve(text,exactGroups,exactPages,false);
    }
    static Result resolve(String text,Set<String> exactGroups,Map<Integer,Set<String>> exactPages,boolean allowPartial) {
        String s=normalized(text);
        if(!CUE.matcher(s).find())return empty(Status.NOT_VOCABULARY);
        Set<String> target=new LinkedHashSet<>();
        Matcher g=GROUP.matcher(s);
        while(g.find()){
            String u=g.group(1);
            target.add(u+g.group(2).toUpperCase(Locale.ROOT));
            // Handle "3A + B" as well as "3A + 3B".
            Matcher following=FOLLOWING_GROUP.matcher(s.substring(g.end()));
            if(following.find())target.add(u+following.group(1).toUpperCase(Locale.ROOT));
        }
        Matcher intro=INTRO.matcher(s);
        if(intro.find())target.add("b".equals(intro.group(1))?"INTROB":"INTRO");
        Matcher unit=UNIT.matcher(s);
        while(unit.find()){
            String u=unit.group(1);
            if(REVISION.matcher(s).find())target.add(u+"R");
            else {
                // A whole unit is only exact if all four subgroups have confirmed lists.
                for(char letter='A';letter<='D';letter++)target.add(u+letter);
            }
        }
        boolean partial=!exactGroups.containsAll(target);
        if(partial){
            if(!allowPartial)return empty(Status.UNAVAILABLE);
            target.retainAll(exactGroups);
            if(target.isEmpty())return empty(Status.UNAVAILABLE);
        }
        Set<String> pages=new LinkedHashSet<>();
        Matcher p=PAGE.matcher(s);
        // A mistaken "str. 6A" is a unit reference, not page 6.
        while(p.find()){
            if(p.end()<s.length()&&Character.isLetter(s.charAt(p.end())))continue;
            int first=Integer.parseInt(p.group(1)),last=p.group(2)==null?first:Integer.parseInt(p.group(2));
            if(last<first||last-first>20)return empty(Status.CHOOSE);
            for(int i=first;i<=last;i++){
                Set<String> pg=exactPages.get(i);
                if(pg==null||pg.isEmpty()||!exactGroups.containsAll(pg)){
                    if(!allowPartial)return empty(Status.UNAVAILABLE);
                    partial=true;
                    if(pg==null)continue;
                    pg=new LinkedHashSet<>(pg);pg.retainAll(exactGroups);
                }
                pages.addAll(pg);
            }
        }
        if(!target.isEmpty()&&!pages.isEmpty()&&!target.equals(pages))return empty(Status.CHOOSE);
        if(target.isEmpty())target.addAll(pages);
        return target.isEmpty()?empty(partial?Status.UNAVAILABLE:Status.CHOOSE):result(partial?Status.PARTIAL:Status.EXACT,target);
    }
}
