import static org.lwjgl.opengl.GL32C.*;
import static java.lang.Math.*;
import java.util.*;
import java.util.List;
import java.util.zip.ZipFile;
import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;

/** Two simultaneous views of independent 1.21.4 poses and packaged shader. */
class Reel extends MotionCheck {
    static final int tier=Integer.getInteger("tier",1);
    static final boolean wide=Boolean.getBoolean("classic");
    static final String shape=wide?"classic":"slim";
    static final String set=System.getProperty("sentinel","human_vanguard");
    static final boolean catalog=System.getProperty("sentinel")!=null;
    static final String sex=System.getProperty("gender","MALE");
    static final String slug=set+"_t"+tier+"_"+sex+"_"+shape;
    static String title(){
        return String.join(" ",Arrays.stream(set.split("_")).map(x->Character.toUpperCase(x.charAt(0))+x.substring(1)).toList());
    }
    static final int S=580;
    static final Color GOLD=new Color(228,185,108), WHITE=new Color(251,237,210);
    static void label(Graphics2D g,String s,int x,int y,int size,Color c,boolean title){
        g.setFont(new Font(title?"Georgia":"Segoe UI",Font.BOLD,size));
        g.setColor(c);
        g.drawString(s,x-g.getFontMetrics().stringWidth(s)/2,y);
    }
    static void jewel(Graphics2D g,int x,int y,int k){
        int[] xs={x-k,x,x+k,x},ys={y,y-k,y,y+k};
        g.setColor(GOLD);g.drawPolygon(xs,ys,4);
        g.fillRect(x-1,y-1,3,3);
    }
    static void smooth(Graphics2D g){
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
    }
    static BufferedImage stage(){
        var image=new BufferedImage(1280,720,BufferedImage.TYPE_INT_RGB);
        var g=image.createGraphics();smooth(g);
        var night=new Color(12,17,29);
        g.setColor(night);g.fillRect(0,0,1280,720);
        for(int x:new int[]{330,950}){
            g.setPaint(new RadialGradientPaint(x,341,305,new float[]{0,.58f,1},
                new Color[]{new Color(59,76,101),new Color(31,43,65),night}));
            g.fillRect(x-300,36,600,615);
            g.setColor(new Color(215,178,122,62));
            g.drawOval(x-165,609,330,32);
            g.setColor(new Color(0,0,0,70));g.fillOval(x-103,612,206,23);
        }
        g.setColor(new Color(171,138,85,125));
        g.drawLine(640,118,640,597);g.drawLine(34,68,389,68);g.drawLine(891,68,1246,68);
        jewel(g,640,105,6);jewel(g,640,610,6);jewel(g,400,68,7);jewel(g,880,68,7);
        label(g,"A S H E N   R E A L M S",640,30,16,GOLD,false);
        label(g,title()+"   \u00b7   T"+tier,640,77,32,WHITE,true);
        label(g,"M3    /    D\u1ef0NG NGO\u1ea0I TUY\u1ebeN",176,698,14,GOLD,false);
        label(g,(catalog?"R4    /    "+(sex.equals("MALE")?"NAM":"N\u1eee")+"    /    ":"V5    /    HUMAN NAM    /    ")+(wide?"CLASSIC":"SLIM"),1100,698,14,GOLD,false);
        g.dispose();return image;
    }
    static void check(Path dir)throws Exception{
        int fb=glGenFramebuffers();glBindFramebuffer(GL_FRAMEBUFFER,fb);
        for(int i=0;i<2;i++){
            int rb=glGenRenderbuffers();glBindRenderbuffer(GL_RENDERBUFFER,rb);
            glRenderbufferStorage(GL_RENDERBUFFER,i==0?GL_RGBA8:GL_DEPTH_COMPONENT24,S,S);
            glFramebufferRenderbuffer(GL_FRAMEBUFFER,i==0?GL_COLOR_ATTACHMENT0:GL_DEPTH_ATTACHMENT,GL_RENDERBUFFER,rb);
        }
        if(glCheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE)throw new AssertionError();
        glViewport(0,0,S,S);glClearColor(0,0,0,0);
        glUniformMatrix4fv(u("ModelViewMat"),false,new float[]{1,0,0,0,0,1,0,0,0,0,1,0,0,-.09f,0,1});
        glUniformMatrix4fv(u("ProjMat"),false,new float[]{2.96f,0,0,0,0,2.96f,0,0,0,0,-1.002f,-1,0,0,-.2f,0});
        glUniform3f(u("Light0_Direction"),-.4f,.8f,.52f);glUniform3f(u("Light1_Direction"),.6f,.25f,-.52f);
        int[] seq=new int[6*100];
        for(int i=0;i<seq.length;i++)seq[i]=4*(i/6)+new int[]{0,1,2,2,3,0}[i%6];
        glBufferData(GL_ELEMENT_ARRAY_BUFFER,seq,GL_STATIC_DRAW);
        var frames=new HashMap<Integer,Map<String,double[]>>();
        for(String line:Files.readAllLines(dir.resolve("reel.tsv"))){
            String[] s=line.split(" ");
            frames.computeIfAbsent(Integer.valueOf(s[0]),x->new HashMap<>()).put(s[1]+" "+s[2],
                Arrays.stream(s,3,9).mapToDouble(Double::parseDouble).toArray());
        }
        if(frames.size()!=360)throw new AssertionError();
        Path src=dir.resolveSibling("split");
        Path stage=dir.getParent().getParent().resolve("m35_vanguard_near");
        try(var z=new ZipFile(System.getProperty("armor",(catalog?dir.resolve("AshenRoyalRegalia.zip"):stage.resolve("server/plugins/AshenRPG/AshenRoyalRegalia.zip")).toString()));
            var skin=new ZipFile((catalog?dir.resolve("skin.zip"):wide?dir.resolveSibling("shapes.zip"):stage.resolve("qa-skin.zip")).toFile())){
            String eq="ashen/textures/entity/equipment/humanoid",key="/sentinel/"+set+"_t"+tier;
            List<Batch> batches=List.of(load(src,skin,shape,catalog?set+"_"+sex+"_"+shape:"minecraft/textures/entity/player/"+(wide?"wide/steve":"slim/kai"),".*"),
                load(src,z,"inner",eq+"_leggings"+key,"body|.*_leg"),load(src,z,"outer",eq+key,".*"));
            String part=System.getProperty("piece","all");
            if(!part.equals("all")){
                String outer=switch(part){
                    case "head"->"head";
                    case "chest"->"body|.*_arm";
                    case "boots"->".*_leg";
                    case "legs"->"(?!)";
                    default->throw new IllegalArgumentException(part);
                };
                batches=List.of(batches.get(0),only(batches.get(1),part.equals("legs")?".*":"(?!)"),only(batches.get(2),outer));
            }
            boolean test=Boolean.getBoolean("sleeves");
            boolean probe=catalog||test;
            Batch tag=probe?SleeveCheck.tagged(batches.get(0)):null;
            try(PrintWriter report=probe?new PrintWriter(Files.newBufferedWriter(dir.resolve(catalog?slug+".csv":Boolean.getBoolean("bare")?"bare.csv":Boolean.getBoolean("outClassic")?"extra.csv":"sleeve.csv"))):null){
            if(probe)report.println("frame,view,shoulder,elbow,forearm");
            var bg=stage();
            int[] pix=new int[S*S];
            var image=new BufferedImage(1280,720,BufferedImage.TYPE_3BYTE_BGR);
            var layer=new BufferedImage(S,S,BufferedImage.TYPE_INT_ARGB);
            int[] pixels=((DataBufferInt)layer.getRaster().getDataBuffer()).getData();
            boolean sample=Boolean.getBoolean("sample");
            for(int i=0;i<360;i++){
                if(!part.equals("all")&&i!=0)continue;
                if(sample&&i!=0&&i!=152&&i!=300)continue;
                var frame=frames.get(i);
                double t=i/30.;
                double yaw=PI*(1-cos(PI*min(t/9.,1)))+.54*sin(PI*max(t-9,0)/3);
                var g=image.createGraphics();smooth(g);g.drawImage(bg,0,0,null);
                for(int j=0;j<2;j++){
                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                    for(int k=0;k<(test&&Boolean.getBoolean("bare")?1:3);k++)if(!batches.get(k).vertices().isEmpty())draw(pose(batches.get(k),frame,List.of(shape,"inner","outer").get(k),.05,j*PI+yaw),0,0);
                    glReadPixels(0,0,S,S,GL_RGBA,GL_UNSIGNED_BYTE,pix);
                    if(glGetError()!=0)throw new AssertionError();
                    if(probe){
                        SleeveCheck.measure(pose(tag,frame,shape,.05,j*PI+yaw),pix,report,i,j,dir);
                        if(test)continue;
                    }
                    int hits=0;
                    for(int n=0;n<pix.length;n++){
                        int v=pix[n];
                        if((v>>>24)!=0){
                            hits++;
                            if(n%S==0||n%S==S-1||n<S||n>=S*(S-1))throw new AssertionError("clip "+i);
                        }
                        pixels[(S-1-n/S)*S+n%S]=Integer.rotateRight(Integer.reverseBytes(v),8);
                    }
                    if(hits<22000)throw new AssertionError("missing "+i);
                    g.drawImage(layer,40+j*620,94,null);
                }
                if(test){g.dispose();continue;}
                label(g,t<1.5?"Quan s\u00e1t":t<3.5?"\u0110i b\u1ed9":t<7.3?"Ch\u1ea1y":t<9.25?"Vung tay":t<10.8?"C\u00fai ng\u01b0\u1eddi":"Tr\u1edf v\u1ec1",640,691,22,WHITE,false);
                g.setColor(GOLD);g.fillRect(0,717,1280*(i+1)/360,3);g.dispose();
                if(sample)ImageIO.write(image,"png",dir.resolve((part.equals("all")?"":part+"-")+(Boolean.getBoolean("series")?"tier"+tier+"-":"")+"reel-"+i+".png").toFile());
                else System.out.write(((DataBufferByte)image.getRaster().getDataBuffer()).getData());
            }
            System.out.flush();
            }
        }
    }
}

/** Repaint skin arms at depth equality only, preserving the original coverage mask. */
class SleeveCheck extends MotionCheck {
    static Batch tagged(Batch skin){
        glBindTexture(GL_TEXTURE_2D,skin.texture());
        int w=glGetTexLevelParameteri(GL_TEXTURE_2D,0,GL_TEXTURE_WIDTH);
        int h=glGetTexLevelParameteri(GL_TEXTURE_2D,0,GL_TEXTURE_HEIGHT);
        int[] pixels=new int[w*h];
        glGetTexImage(GL_TEXTURE_2D,0,GL_RGBA,GL_UNSIGNED_BYTE,pixels);
        for(int i=0;i<w*h;i++){
            int row=(i/w*64/h)%16;
            // Top cap and sides through ten skin pixels. Omit the bottom cap (hands).
            int zone=row<8?255:row<10?255<<8:row<14?255<<16:0;
            pixels[i]=(pixels[i]&0xff000000)|zone;
        }
        int tex=glGenTextures();
        glBindTexture(GL_TEXTURE_2D,tex);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,w,h,0,GL_RGBA,GL_UNSIGNED_BYTE,pixels);
        return new Batch(only(skin,".*_arm").vertices().stream().filter(v->v.data()[9]<.5f).toList(),tex);
    }
    static void measure(Batch marker,int[] pixels,PrintWriter report,int i,int j,Path dir)throws Exception{
        glClear(GL_COLOR_BUFFER_BIT);
        glDepthFunc(GL_EQUAL);
        draw(marker,0,0);
        glDepthFunc(GL_LESS);
        int s=(int)Math.sqrt(pixels.length);
        int[] mask=new int[pixels.length];
        glReadPixels(0,0,s,s,GL_RGBA,GL_UNSIGNED_BYTE,mask);
        int[] count=new int[3];
        boolean capture=!Reel.catalog&&!Boolean.getBoolean("outClassic")&&!Boolean.getBoolean("bare")&&j==0&&(i==0||i==152||i==240||i==300);
        BufferedImage img=capture?new BufferedImage(s,s,BufferedImage.TYPE_INT_RGB):null;
        for(int p=0;p<mask.length;p++){
            int rgb=mask[p]&0xffffff;
            int zone=rgb==0?-1:(rgb&255)!=0?0:(rgb&65280)!=0?1:2;
            if(zone>=0)count[zone]++;
            if(capture)img.setRGB(p%s,s-1-p/s,zone<0?Integer.reverseBytes(pixels[p])>>>8:new int[]{0xff0044,0x00fe77,0x00bbff}[zone]);
        }
        if(capture)ImageIO.write(img,"png",dir.resolve("sleeve-"+i+".png").toFile());
        report.println(i+","+j+","+count[0]+","+count[1]+","+count[2]);
        if(glGetError()!=0)throw new AssertionError();
    }
}