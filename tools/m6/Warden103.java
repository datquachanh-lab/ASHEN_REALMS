package com.ashenrealms.rpg.listeners;

import java.util.*;
import java.nio.file.*;
import java.io.PrintWriter;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import static java.lang.Math.*;

/** Compare one warning pulse per site at 24 headings. No arena clipping or network cost assumptions. */
public class Warden103 {
    record Dot(double x,double z,boolean edge) {}
    static List<Dot> before(Area a,double c,double s){
        var dots=new ArrayList<Dot>();
        double r=a.range();
        for(double x=-r;x<=r;x+=.9)for(double z=-r;z<=r;z+=.9){
            if(WardenWarningTest.hits(a,x*c+z*s,z*c-x*s))dots.add(new Dot(x,z,false));
        }
        return dots;
    }
    static List<Dot> after(Area a,double c,double s){
        return WardenWarning.trace(a).stream().map(p->new Dot(c*p.forward()-s*p.side(),
                s*p.forward()+c*p.side(),p.edge())).toList();
    }
    static void panel(PrintWriter svg,List<Dot> dots,int x,int y,double scale){
        svg.printf("<g transform='translate(%d %d)'>%n",x,y);
        for(var p:dots)svg.printf("<circle cx='%.2f' cy='%.2f' r='%.1f' fill='%s'/>%n",
                p.z*scale,-p.x*scale,p.edge?2.5:1.9,p.edge?"#ff553a":"#ffb547");
        svg.println("<path d='M0 -6L5 4L0 2L-5 4Z' fill='white'/></g>");
    }
    public static void main(String[] args)throws Exception{
        Locale.setDefault(Locale.ROOT);
        var moves=WardenWarningTest.attacks();
        var out=Path.of(args[0]);
        try(var csv=new PrintWriter(Files.newBufferedWriter(out.resolve("warden103.csv")));
            var svg=new PrintWriter(Files.newBufferedWriter(out.resolve("warden103.svg")))){
            csv.println("floor,clip,shape,old_min,old_max,old_sum_24,new_per_heading,new_sum_24");
            svg.println("""
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 690" width="1050" height="690">
                <rect width="1050" height="690" fill="#101725" rx="18"/>
                <g text-anchor="middle" font-family="Arial,sans-serif" fill="#f9deb6" font-size="19">
                <text x="175" y="42">Sylvaris · Quét cành</text>
                <text x="525" y="42">Khazrund · Địa chấn</text>
                <text x="875" y="42">Drak'Gor · Ba tia</text>
                <path d="M30 345H1020M350 60V635M700 60V635" stroke="#364358"/>
                """);
            for(int i=0;i<moves.size();i++){
                var m=moves.get(i);
                var a=m.area();
                var old=new IntSummaryStatistics();
                for(int angle=0;angle<360;angle+=15)
                    old.accept(before(a,cos(toRadians(angle)),sin(toRadians(angle))).size());
                int count=after(a,1,0).size();
                csv.printf("%d,%s,%s,%d,%d,%d,%d,%d%n",2+i/8,m.clip(),a.shape(),old.getMin(),old.getMax(),old.getSum(),count,24*count);
                int col=List.of(0,14,21).indexOf(i);
                if(col<0)continue;
                int x=175+350*col,y=col==1?184:274;
                double scale=(col==1?111:189)/a.range();
                panel(svg,before(a,1,0),x,y,scale);
                panel(svg,after(a,1,0),x,y+300,scale);
                svg.printf("<text x='%d' y='326'>Trước · %d</text><text x='%d' y='626'>Sau · %d</text>%n",x,before(a,1,0).size(),x,count);
            }
            svg.println("<text x='525' y='668' font-size='16' fill='#bdc9d8'>Số điểm mỗi nhịp · Viền đỏ cam, lòng vàng · Tỉ lệ riêng từng cột</text></g></svg>");
        }
    }
}
