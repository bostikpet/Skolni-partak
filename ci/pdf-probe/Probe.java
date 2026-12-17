package cz.skolnipartak.prototyp;
import android.graphics.*;
import android.graphics.pdf.PdfRenderer;
import android.graphics.pdf.content.PdfPageTextContent;
import android.graphics.pdf.models.selection.*;
import android.os.ParcelFileDescriptor;
import java.io.*;
import java.util.*;

public class Probe {
    static String norm(String text){
        return text.toLowerCase(Locale.ROOT).replaceAll("[^\\p{L}0-9]","");
    }
    static String select(PdfRenderer.Page page,int x,int y){
        SelectionBoundary b=new SelectionBoundary(new Point(x,y));
        PageSelection selection=page.selectContent(b,b);
        if(selection==null)return "";
        StringBuilder text=new StringBuilder();
        for(PdfPageTextContent c:selection.getSelectedTextContents())text.append(c.getText());
        return norm(text.toString());
    }
    public static void main(String[] args)throws Exception{
        for(String path:args){
            try(PdfRenderer doc=new PdfRenderer(ParcelFileDescriptor.open(new File(path),ParcelFileDescriptor.MODE_READ_ONLY));
                PdfRenderer.Page page=doc.openPage(0);
                BufferedReader in=new BufferedReader(new FileReader(path.replace(".pdf",".tsv")))){
                List<PdfPageTextContent> parts=page.getTextContents();
                int width=page.getWidth(),height=page.getHeight();
                float scale=2400f/Math.max(width,height);
                int bw=Math.round(width*scale),bh=Math.round(height*scale);
                Bitmap image=Bitmap.createBitmap(bw,bh,Bitmap.Config.ARGB_8888);
                page.render(image,null,null,PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY);
                List<WeekLinks> active=WeekLinks.Scan.read(page,image);
                if(active.isEmpty())throw new AssertionError(path);
                System.out.println("LINKS "+new File(path).getName()+" "+active.size());
                image.recycle();
                System.out.println("PAGE "+new File(path).getName()+" "+parts.size()+" "+width+" "+height);
                String[] subjects={"Mat","Fyz","Pří","Děj","Čes","Ang","Zem","Inf"};
                Map<RectF,String> labels=new HashMap<>();
                for(String label:subjects){
                    for(android.graphics.pdf.models.PageMatchBounds match:page.searchText(label)){
                        for(RectF rect:match.getBounds()){
                            if(rect.centerX()>width*.21f && rect.centerX()<width*.27f &&
                               select(page,Math.round(rect.centerX()),Math.round(rect.centerY())).equals(norm(label))){
                                labels.put(rect,label);
                                System.out.println("LABEL "+label+" "+rect.centerX()+" "+rect.centerY());
                            }
                        }
                    }
                }
                String line;
                while((line=in.readLine())!=null){
                    String[] t=line.split("\\t");
                    float x=Float.parseFloat(t[1]),y=Float.parseFloat(t[2]);
                    String key=norm(t[3]);
                    int hits=0,exact=0,contains=0;
                    for(PdfPageTextContent c:parts)for(RectF r:c.getBounds())if(r.contains(x,y)){
                        hits++;
                        String n=norm(c.getText());
                        if(n.equals(key))exact++;
                        if(n.contains(key))contains++;
                    }
                    Set<String> nearby=new HashSet<>();
                    for(RectF rect:labels.keySet())if(Math.abs(rect.centerY()-y)<5)nearby.add(labels.get(rect));
                    System.out.println("ROW "+t[0]+" "+(nearby.size()==1?nearby.iterator().next():"-"));
                    StringBuilder bits=new StringBuilder();
                    for(int sw:new int[]{1080,1920})for(int zoom:new int[]{1,2,4}){
                        int sh=sw==1080?1710:870;
                        float z=sw*zoom/(float)bw;
                        Matrix m=new Matrix(),back=new Matrix();
                        m.setScale(z,z);
                        m.postTranslate(Math.min(0,Math.max(sw-bw*z,sw/2f-x*bw/width*z)),
                            Math.min(0,Math.max(sh-bh*z,sh/2f-y*bh/height*z)));
                        if(!m.invert(back))throw new AssertionError();
                        float[] pt={x*bw/width,y*bh/height};
                        m.mapPoints(pt);
                        for(int dy:new int[]{0,-18,18}){
                            float[] touch={Math.round(pt[0]),Math.round(pt[1])+dy};
                            back.mapPoints(touch);
                            String s=select(page,Math.round(touch[0]*width/bw),Math.round(touch[1]*height/bh));
                            bits.append(s.equals(key)?'Y':s.isEmpty()?'-':'N');
                        }
                    }
                    System.out.println("H "+t[0]+" "+hits+" "+exact+" "+contains+" "+bits);
                }
            }
        }
        System.out.println("PROBE_DONE");
    }
}
