        boolean tracking;
        float startX,startY;
        Runnable restorePdf;
        WeekTap onLink;
        void detectTap(android.view.MotionEvent e){
            int a=e.getActionMasked();
            if(a==android.view.MotionEvent.ACTION_DOWN){
                tracking=true;startX=e.getX();startY=e.getY();return;
            }
            if(a==android.view.MotionEvent.ACTION_CANCEL||e.getPointerCount()!=1||
                Math.hypot(e.getX()-startX,e.getY()-startY)>android.view.ViewConfiguration.get(getContext()).getScaledTouchSlop())tracking=false;
            if(tracking&&a==android.view.MotionEvent.ACTION_UP&&e.getEventTime()-e.getDownTime()<android.view.ViewConfiguration.getLongPressTimeout()){
                tracking=false;
                android.graphics.Matrix inv=new android.graphics.Matrix();
                float[] pt={e.getX(),e.getY()};
                if(matrix.invert(inv)){
                    inv.mapPoints(pt);
                    onLink.tap(pt[0],pt[1]);
                }
            }
        }
