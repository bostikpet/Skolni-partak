package cz.skolnipartak.prototyp;

/** The confirmed assessment row is day • subject • assignment. */
final class AssessmentLink {
    private static final String[][] LEGACY={
        {"Mat","mat"},{"M","mat"},{"Fyz","fyz"},{"F","fyz"},{"Pří","pri"},{"Př","pri"},
        {"Čes","ces"},{"ČJ","ces"},{"Děj","dej"},{"Zem","zem"},{"Inf","inf"},
        {"Ang","ang"},{"AJ","ang"},{"VO","vo"},{"Výchova osobnosti","vo"}
    };
    static WeekLinks parse(String row,Grade grade){
        if(row==null||grade==null)return null;
        String[] parts=row.split("\\s*•\\s*",3);
        if(parts.length!=3||parts[2].trim().isEmpty())return null;
        String label=WeekLinks.clean(parts[1]);
        String subject=null;
        for(String[] pair:grade.subjects)
            if(label.equals(WeekLinks.clean(pair[0]))||label.equals(WeekLinks.clean(pair[1])))subject=pair[0];
        String[][] aliases=grade.labels();
        if(aliases!=null)for(String[] pair:aliases)if(label.equals(WeekLinks.clean(pair[0])))subject=pair[1];
        if(grade.legacy()&&subject==null)for(String[] pair:LEGACY)if(label.equals(WeekLinks.clean(pair[0])))subject=pair[1];
        return subject!=null&&grade.title(subject)!=null?new WeekLinks(subject,WeekLinks.clean(parts[2]),parts[2],null):null;
    }
}
