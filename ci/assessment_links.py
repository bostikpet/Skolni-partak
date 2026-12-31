"""Upcoming home assessments reuse the exact same destinations as PDF links."""
def integrate(main):
    def edit(old,new):
        nonlocal main
        if main.count(old)!=1:
            raise ValueError(("assessment integration",old,main.count(old)))
        main=main.replace(old,new)
    edit('item.setPadding(dp(8),dp(6),dp(8),dp(6));block(assessmentTarget,item);',
         'item.setPadding(dp(8),dp(6),dp(8),dp(6));if(AssessmentLink.parse(exam,grade())!=null)clickable(item,()->openAssessment(exam));block(assessmentTarget,item);')
    edit('private void followWeek(android.app.Dialog dialog,WeekPosition origin,WeekLinks link){\n        if(!dialog.isShowing()||busy())return;',
    '''private void openAssessment(String exam){
        WeekLinks link=AssessmentLink.parse(exam,grade());
        if(link!=null)followWeek(null,null,link);
    }
    private boolean startPlanTarget(android.app.Dialog dialog,WeekPosition pos){
        if(busy())return false;
        if(dialog==null)return true;
        if(!dialog.isShowing())return false;
        dialog.dismiss();enter("weekpdf");weekReturn=pos;return true;
    }
    private void followWeek(android.app.Dialog dialog,WeekPosition origin,WeekLinks link){
        if((dialog!=null&&!dialog.isShowing())||busy())return;''')
    edit('if(dialog.isShowing()&&!busy())result.targets.get(i).open.run();',
         'if((dialog==null||dialog.isShowing())&&!busy())result.targets.get(i).open.run();')
    edit('if(!dialog.isShowing())return;\n        dialog.dismiss();enter("weekpdf");weekReturn=origin;',
         'if(!startPlanTarget(dialog,origin))return;')
    edit('if(!dialog.isShowing())return;\n        dialog.dismiss();enter("weekpdf");weekReturn=pos;\n        diktatyMenu(area);',
         'if(!startPlanTarget(dialog,pos))return;\n        diktatyMenu(area);')
    edit('if(!dialog.isShowing())return;\n        dialog.dismiss();\n        enter("weekpdf");weekReturn=pos;',
         'if(!startPlanTarget(dialog,pos))return;')
    return main
