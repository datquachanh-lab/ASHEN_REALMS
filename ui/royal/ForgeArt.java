import java.awt.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.io.*;
import java.nio.file.*;
import java.util.*;

class ForgeArt {
 static BufferedImage plate, icons, out;
 static Graphics2D g;
 static final int ink=0x49352d, gold=0xffcc62, rim=0x804322, ivory=0xffedc1;
 static String[] roles={"Vanguard","Arcanist","Ranger","Warden"}, races={"Human","High Elf","Dwarf","Drakari","Beastfolk","Umbrakin","Seraphim"};
 static int[] hues={0xeb2736,0x176eff,0x6dbc1c,0xa442db};
 static BufferedImage img(int w,int h){return new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);}
 static void canvas(int w,int h){
   out=img(w*4,h*4);g=out.createGraphics();g.scale(4,4);
   g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
   g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
 }
 static void save(String file,BufferedImage b)throws Exception{
   var f=new File("draw/"+file+".png");f.getParentFile().mkdirs();ImageIO.write(b,"png",f);
 }
 static void box(int x,int y,int w,int h,int bg,int stroke){
   g.setColor(new Color(bg));g.fillRoundRect(x,y,w,h,4,4);
   g.setStroke(new BasicStroke(.55f));g.setColor(new Color(stroke));g.drawRoundRect(x,y,w,h,4,4);
 }
 static void txt(String s,double x,double y,double size,int color,boolean centered,int max){
   var t=g.create(); Graphics2D p=(Graphics2D)t;p.scale(.25,.25);
   p.setFont(new Font(size>=8?"Times New Roman":"Tahoma",Font.BOLD,(int)Math.round(size*4)));
   int w=p.getFontMetrics().stringWidth(s);p.translate(4*x,4*y);
   double ratio=Math.min(1,max*4.0/Math.max(1,w));p.scale(ratio,1);
   p.setColor(new Color(color));p.drawString(s,centered?-w/2:0,0);p.dispose();
 }
 static void icon(int id,int x,int y,int size){
   int a=icons.getWidth()/6,u=id%6*a,v=id/6*a;
   g.drawImage(icons,x,y,x+size,y+size,u+3,v+3,u+a-3,v+a-3,null);
 }
 static void plate(String title,int height){
   canvas(224,height);
   int w=plate.getWidth(),h=plate.getHeight();
   g.drawImage(plate,0,0,224,23,0,0,w,171,null);
   g.drawImage(plate,0,23,224,height-13,0,171,w,h-120,null);
   g.drawImage(plate,0,height-13,224,height,0,h-120,w,h,null);
   txt(title,112,13,9.5,ink,true,116);
 }
 static void token(int x,int y,int size){
   box(x,y,size,size,0x512c17,0x341707);box(x+1,y+1,size-2,size-2,0x281e21,0xeeb25b);
   g.setPaint(new GradientPaint(x,y,new Color(0x65402d),x,y+size-2,new Color(0x100f1b)));
   g.fillRect(x+2,y+2,size-4,size-4);
   g.setStroke(new BasicStroke(.36f));
   for(int u:new int[]{1,-1})for(int v:new int[]{1,-1}){
     int a=u>0?x+1:x+size-1,b=v>0?y+1:y+size-1;
     g.setColor(new Color(0x8a4b24));g.drawLine(a+u*4,b+v,a+u,b+v*4);
     g.setColor(new Color(0xffdb89));g.drawLine(a+u*4,b,a,b+v*4);
   }
   g.setColor(new Color(0xffeb92));g.fillRect(x+2,y+1,3,1);g.fillRect(x+size-5,y+size-2,3,1);
 }
 static void banner(int cx,int y,int w,String label){
   box(cx-w/2,y,w,10,0x462316,0xae681e);txt(label,cx,y+7,5.75,ivory,true,w-5);
 }
 static void bar(int x,int y,int length,int c){
   g.setColor(new Color(c));g.fillRect(x,y,length,4);
   g.setColor(new Color(0x99ffffff,true));g.fillRect(x,y,length,1);
   g.setColor(new Color(0x66110000,true));g.fillRect(x,y+3,length,1);
 }
 static void profile(boolean preview)throws Exception{
   plate("HỒ SƠ NHÂN VẬT",156);
   box(11,24,48,69,0x381e19,0x875013);
   box(12,25,46,67,0x151522,0xf4b443);
   String[] names={"Tên","Chủng tộc","Lớp","Cấp","XP","Tầng","Vàng"};
   int[] pos={25,36,47,24,32,40,48};
   for(int i=0;i<7;i++){
     int x=i<3?64:147;
     if(i<3) icon(new int[]{5,24,0}[i],x,pos[i]-3,7); else {g.setColor(new Color(0x995734));g.fillPolygon(new int[]{x,x+3,x+6,x+3},new int[]{pos[i],pos[i]-3,pos[i],pos[i]+3},4);g.setColor(new Color(gold));g.fillRect(x+2,pos[i]-1,2,2);}
     txt(names[i],x+8,pos[i]+3,5.5,ink,false,i<3?30:20);
   }
   g.setColor(new Color(0x995734));g.fillRect(143,22,1,28);
   box(64,53,148,10,0xf7d297,0x854827);icon(31,66,54,8);
   txt("Hướng dẫn",76,60,5.6,ink,false,35);
   for(int i=0;i<4;i++){
     int y=66+7*i;
     g.setColor(new Color(hues[i]));
     if(i==0){g.fillOval(65,y,4,4);g.fillOval(68,y,4,4);g.fillPolygon(new int[]{65,72,68},new int[]{y+2,y+2,y+6},3);}
     if(i==1){g.fillOval(66,y+1,5,5);g.fillPolygon(new int[]{68,66,71},new int[]{y-1,y+3,y+3},3);}
     if(i==2)g.fillPolygon(new int[]{68,72,69,71,65,68,65},new int[]{y,y,y+2,y+2,y+6,y+3,y+3},7);
     if(i==3){g.fillOval(65,y,6,6);g.setColor(Color.WHITE);g.drawArc(66,y+1,4,4,60,250);}
     txt(new String[]{"HP","MP","STA","Poise"}[i],74,y+5,5.5,ink,false,17);
     box(93,y,66,6,0x907d6e,ink);
   }
   String[] ns={"STR","INT","VIT","AGI","DEX","WIS","DEF","CRIT","RES"};
   for(int i=0;i<2;i++){
     int cx=60+i*104;box(cx-48,100,96,46,0xffdfaf,0x97562d);
     banner(cx,95,82,"");txt(i==0?"Chỉ số cơ bản":"Phòng thủ & Chí mạng",cx+5,102,5.5,ivory,true,66);
     icon(i==0?0:1,cx-40,94,11);
   }
   for(int i=0;i<9;i++){
     int x=i<5?24:128,y=106+(i<5?i:i-5)*8;
     icon(new int[]{0,6,19,30,13,25,1,5,10}[i],x,y,8);
     txt(ns[i],x+11,y+6,6,ink,false,19);
   }
   if(preview){
     g.drawImage(portrait(0,0),13,26,44,65,null);
     String[] vals={"Aren","Human","Vanguard","1","0","1","150"};
     for(int i=0;i<7;i++)txt(vals[i],i==1?106:i==0?85:i<3?88:179,pos[i]+3,5.8,ink,false,34);
     txt("Tầng 1  •  Đã hoàn thành",114,60,5.8,ink,false,93);
     for(int i=0;i<4;i++){
       bar(94,67+7*i,new int[]{29,26,35,26}[i],hues[i]);
       txt(new String[]{"45/100","20/50","55/100","20/50"}[i],165,71+7*i,5.5,ink,false,41);
     }
     for(int i=0;i<9;i++)txt(i==7?"5%":"10",i<5?57:161,112+(i<5?i:i-5)*8,6,ink,false,37);
   }
 }
 static BufferedImage portrait(int race,int gender)throws Exception{
   var b=img(176,260);var p=b.createGraphics();
   String name=races[race].replace(" ","_")+"_"+(gender==0?"Male":"Female");
   var v=ImageIO.read(new File("../../asset_workspace/characters_14_v5/Previews/"+name+".png"));
   p.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
   p.drawImage(v,0,0,176,234,750,249,1320,1019,null);
   p.setColor(new Color(0xffc65e));p.drawRect(0,0,175,258);
   p.setFont(new Font("Tahoma",Font.BOLD,17));String text=races[race]+" · "+(gender==0?"Nam":"Nữ");
   p.drawString(text,(176-p.getFontMetrics().stringWidth(text))/2,252);p.dispose();return b;
 }
 static void page(int page,boolean preview)throws Exception{
   int height=page<3?102:156;
   plate(new String[]{"CHỌN CHỦNG TỘC","CHỌN GIỚI TÍNH","CHỌN LỚP","SỔ KỸ NĂNG","LÒ RÈN ASHEN"}[page],height);
   if(page<3){
     String[] keys=page==0?races:page==1?new String[]{"Nam","Nữ"}:roles;
     banner(112,29,150,new String[]{"Bảy chủng tộc","Chọn diện mạo cho nhân vật","Chọn con đường chiến đấu"}[page]);
     for(int i=0;i<keys.length;i++){
       int cx=page==0?58+18*i:page==1?76+72*i:58+36*i;
       token(cx-9,67,18);txt(keys[i],cx,64,5.5,ink,true,page==0?15:33);
       int k=page==0?24+i:page==1?5+i*25:i*6;
       icon(k,cx-8,42,16);
     }
     return;
   }
   if(page==3){
     banner(112,26,140,"Thanh kỹ năng  •  Ô 1 – 7");
     txt("Đánh thường",61,56,5.4,ink,true,42);txt("Kỹ năng lớp",161,56,5.4,ink,true,43);
     txt("Chuột trái",61,64,5,ink,true,42);txt("Chuột phải",161,64,5,ink,true,43);
     for(int i=0;i<7;i++){
       int cx=58+18*i;
       token(cx-9,85,18);txt(""+(i+1),cx,82,6,ink,true,12);
       if(preview)icon(new int[]{12,13,14,15,16,30,17}[i],cx-8,86,16);
     }
     txt("Ô 6  ·  Chủng tộc       •       Ô 7  ·  Tuyệt kỹ",112,114,5.5,ink,true,161);
     txt("Hồi chiêu",59,133,5.2,ink,true,36);txt("Hồ sơ",164,133,5.2,ink,true,32);
     if(preview){icon(12,104,50,16);}
   }else{
     for(int i=0;i<6;i++){
       int cx=40+18*i;
       token(cx-9,49,18);
       txt(new String[]{"Rèn","Nâng","Sửa","Rune","Ghép","Chỉ số"}[i],cx,46,5.2,ink,true,17);
       if(preview)icon(i==5?25:i+31,cx-8,50,16);
     }
     banner(112,26,155,"Kiểm tra vật phẩm và chi phí trước khi xác nhận");
     txt("Vàng",166,46,5.5,ink,true,27);
     token(157,49,18);
     for(int i=0;i<21;i++){int x=50+i%7*18,y=68+i/7*18;
       box(x,y,16,16,0xe0b579,0xad673a);
       if(preview&&i<5)icon(new int[]{0,5,3,1,4}[i],x+1,y+1,14);
     }
     token(103,121,18);
     if(preview){icon(31,104,122,16);}
     txt("Thao tác",82,132,5.8,ink,true,35);txt("đã chọn",142,132,5.8,ink,true,35);
   }
 }
 static void hot(boolean preview){
   canvas(182,22);
   box(0,0,182,22,0x47271e,0x180f10);
   for(int i=0;i<9;i++){
     token(1+20*i,1,20);
     if(preview&&i<7)icon(new int[]{12,13,14,15,16,30,17}[i],3+20*i,3,16);
     if(i>=7){g.setColor(new Color(0x433330));g.fillRect(3+i*20,3,16,16);}
     if(i>0){
       int x=i*20+1;
       g.setColor(new Color(0x461e10));g.fillPolygon(new int[]{x-2,x,x+2,x},new int[]{11,7,11,15},4);
       g.setColor(new Color(i==5?0xcc98ff:0xffb63d));g.fillPolygon(new int[]{x-1,x,x+1,x},new int[]{11,8,11,14},4);
       g.setColor(new Color(0xfff7c0));g.fillRect(x-1,10,1,1);
     }
     if(i==5||i==6){g.setColor(new Color(i==5?0xa589ff:0xffb72d));g.fillRect(7+20*i,20,8,1);}
   }
 }
 static void cut(int page)throws Exception{
   if(page<5){
     int[] slots=switch(page){
       case 0 -> new int[]{10,11,12,13,14,15,16};
       case 1 -> new int[]{11,15};
       case 2 -> new int[]{10,12,14,16};
       case 3 -> new int[]{13,19,20,21,22,23,24,25,39,41};
       default -> new int[]{0,1,2,3,4,5,7,10,11,12,13,14,15,16,19,20,21,22,23,24,25,28,29,30,31,32,33,34,40};
     };
     g.setComposite(AlphaComposite.Clear);
     for(int slot:slots)g.fillRect(32+slot%9*18,50+slot/9*18,16,16);
   }
   int h=page<3?51:52;
   for(int i=0;i<(page<3?8:12);i++)tile("bg"+page+"_"+i,out.getSubimage(i%4*224,i/4*h*4,224,h*4));
 }
 static void tile(String name,BufferedImage b)throws Exception{
    if(b.getRGB(b.getWidth()-1,0)>>>24==0)b.setRGB(b.getWidth()-1,0,0x01000000);
    save(name,b);
 }
 static void font()throws Exception{
   canvas(48,42);
   for(int i=0;i<96;i++){
     int x=i%16*3,y=i/16*7;
     txt(""+(char)(32+i),x,y+5.5,5.4,ink,false,3);
     out.setRGB(4*x+11,4*y,0x01000000);
   }
   save("digits",out);
   for(int y:new int[]{22,33,21,29,37})for(int i=0;i<6;i++){
     var strip=img(192,(45-y)*4);var p=strip.createGraphics();
     p.drawImage(out.getSubimage(0,i*28,192,28),0,0,null);p.dispose();save("digits"+y+"_"+i,strip);
   }
   for(int i=0;i<4;i++){
      canvas(4,4);bar(0,0,4,hues[i]);save("bar"+i,out);
   }
   for(int i=0;i<3;i++){
      canvas(76,9);txt(new String[]{"Chưa hoàn thành","Đã hoàn thành","Chưa chọn"}[i],0,7,5.6,ink,false,75);tile("text"+i,out.getSubimage(0,0,248,36));
   }
   for(int i=0;i<14;i++){
     var b=portrait(i/2,i%2);
     tile("p"+i+"_0",b.getSubimage(0,0,176,128));tile("p"+i+"_1",b.getSubimage(0,128,176,132));
   }
 }
 public static void main(String[] args)throws Exception{
   plate=ImageIO.read(new File("panel.png"));icons=ImageIO.read(new File("atlas.png"));
   for(int i=0;i<36;i++){canvas(16,16);icon(i,0,0,16);save("icon"+i,out);}
   for(int i=0;i<7;i++)for(int j=0;j<2;j++)save("look"+(i*2+j),portrait(i,j));
   font();profile(false);cut(5);save("profile",out);profile(true);save("demo-profile",out);
   for(int i=0;i<5;i++){page(i,false);cut(i);save("page"+i,out);page(i,true);save("demo-"+i,out);}
   for(int j=0;j<4;j++){hot(false);for(int i=0;i<7;i++)icon(i==5?24+j:6*j+(i==6?5:i),3+20*i,3,16);save("demo-bar"+j,out);}hot(false);save("hotbar",out);hot(true);save("demo-hotbar",out);
   canvas(24,23);g.setStroke(new BasicStroke(1.1f));g.setColor(new Color(0xffbc34));g.drawRect(1,1,22,21);
   g.setColor(new Color(0xfff6bf));g.drawRect(2,2,20,19);save("hotbar_selection",out);
 }
}
