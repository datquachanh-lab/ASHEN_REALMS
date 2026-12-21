import static org.lwjgl.opengl.GL32C.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.awt.image.*;
import java.awt.*;
import java.io.*;
import javax.imageio.ImageIO;

class HouseView extends MotionCheck {
    static String[] races="human high_elf dwarf drakari beastfolk umbrakin seraphim".split(" ");
    static String[] roles="vanguard ranger arcanist warden".split(" ");
    static int[] buf=new int[N*N];
    static void check(Path dir)throws Exception{
        glViewport(0,0,N,N);
        glClearColor(.06f,.095f,.16f,1);
        glUniform3f(u("Light0_Direction"),-.4f,.8f,.52f);
        glUniform3f(u("Light1_Direction"),.6f,.25f,-.52f);
        glUniformMatrix4fv(u("ModelViewMat"),false,new float[]{1,0,0,0,0,1,0,0,0,0,1,0,0,-.09f,0,1});
        glUniformMatrix4fv(u("ProjMat"),false,new float[]{2.96f,0,0,0,0,2.96f,0,0,0,0,-1.002f,-1,0,0,-.2f,0});
        int[] seq=new int[6*100];
        for(int i=0;i<seq.length;i++)seq[i]=4*(i/6)+new int[]{0,1,2,2,3,0}[i%6];
        glBufferData(GL_ELEMENT_ARRAY_BUFFER,seq,GL_STATIC_DRAW);
        var frames=new HashMap<Integer,Map<String,double[]>>();
        for(String line:Files.readAllLines(dir.resolve("reel.tsv"))){
            var s=line.split(" ");
            frames.computeIfAbsent(Integer.valueOf(s[0]),x->new HashMap<>()).put(s[1]+" "+s[2],
                Arrays.stream(s,3,9).mapToDouble(Double::parseDouble).toArray());
        }
        if(System.getProperty("timing")!=null){Class.forName("AtlasTiming").getDeclaredMethod("check",Path.class,Map.class).invoke(null,dir,frames);return;}
        if(Boolean.getBoolean("mixed")){MixedView.check(dir,frames);return;}
        boolean trial=Boolean.getBoolean("study");
        var dest=dir.resolve(trial?"study":"results");
        Files.createDirectories(dest);
        Path geom=dir.resolveSibling("split");
        String eq="ashen/textures/entity/equipment/humanoid";
        try(var z=new ZipFile(dir.resolve(trial?"study.zip":"AshenRoyalRegalia.zip").toFile());
            var skins=new ZipFile(dir.resolve("skin.zip").toFile());
            var log=new PrintWriter(Files.newBufferedWriter(dest.resolve("views.csv")))){
            log.println("key,sex,shape,frame,yaw,pixels,sleeve");
            for(String race:races){
                if(!System.getProperty("house",race).equals(race))continue;
                for(String sex:new String[]{"MALE","FEMALE"}){
                    var board=new BufferedImage(7*180,4*330,BufferedImage.TYPE_INT_RGB);
                    var g=board.createGraphics();Reel.smooth(g);
                    g.setColor(new Color(10,15,28));g.fillRect(0,0,board.getWidth(),board.getHeight());
                    for(int j=0;j<4;j++){
                        String role=roles[j],id=race+"_"+role;
                        for(String shape:new String[]{"classic","slim"}){
                            if(trial&&(!shape.equals(sex.equals("MALE")?"classic":"slim")))continue;
                            var human=load(geom,skins,shape,id+"_"+sex+"_"+shape,".*");
                            var tag=SleeveCheck.tagged(human);
                            for(int t=1;t<=7;t++){
                                if(trial&&t!=1&&t!=7)continue;
                                String k=id+"_t"+t,key="/sentinel/"+k;
                                var in=load(geom,z,"inner",eq+"_leggings"+key,"body|.*_leg");
                                var armor=load(geom,z,"outer",eq+key,".*");
                                for(int index:trial?new int[]{0,1}:new int[]{0,1,152,240,300}){
                                    double angle=switch(index){case 0->.1;case 1->Math.PI;case 152->1.1;case 240->-.65;default->-2.6;};
                                    var pose=frames.get(index);
                                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                                    draw(pose(human,pose,shape,.05,angle),0,0);
                                    draw(pose(in,pose,"inner",.05,angle),0,0);
                                    draw(pose(armor,pose,"outer",.05,angle),0,0);
                                    glReadPixels(0,0,N,N,GL_RGBA,GL_UNSIGNED_BYTE,buf);
                                    int bg=buf[0],hits=0;
                                    for(int i=0;i<buf.length;i++)if(buf[i]!=bg){
                                        hits++;
                                        if(i<N||i>=N*(N-1)||i%N==0||i%N==N-1)throw new AssertionError(k+" clipped");
                                    }
                                    if(hits<6000)throw new AssertionError(k+" missing");
                                    boolean show=shape.equals(sex.equals("MALE")?"classic":"slim");
                                    if(show&&(index==0||trial)){
                                        int x=(trial?(t==1?0:3)+index:t-1)*180,y=330*j;
                                        var img=new BufferedImage(N,N,BufferedImage.TYPE_INT_RGB);
                                        for(int i=0;i<buf.length;i++)img.setRGB(i%N,N-1-i/N,Integer.reverseBytes(buf[i])>>>8);
                                        g.drawImage(img,x,y,x+180,y+294,70,13,250,307,null);
                                        Reel.label(g,role+"   T"+t,x+90,y+313,14,Reel.GOLD,false);
                                    }
                                    glClearColor(0,0,0,0);glClear(GL_COLOR_BUFFER_BIT);glDepthFunc(GL_EQUAL);
                                    draw(pose(tag,pose,shape,.05,angle),0,0);
                                    glDepthFunc(GL_LESS);glClearColor(.06f,.095f,.16f,1);
                                    glReadPixels(0,0,N,N,GL_RGBA,GL_UNSIGNED_BYTE,buf);
                                    int exposed=0;for(int pixel:buf)if((pixel&0xffffff)!=0)exposed++;
                                    log.println(k+","+sex+","+shape+","+index+","+angle+","+hits+","+exposed);
                                    if(glGetError()!=0)throw new AssertionError(k);
                                }
                                glDeleteTextures(in.texture());glDeleteTextures(armor.texture());
                            }
                            glDeleteTextures(human.texture());glDeleteTextures(tag.texture());
                        }
                    }
                    g.dispose();ImageIO.write(board,"png",dest.resolve(race+"_"+sex+".png").toFile());
                    log.flush();System.out.println(race+" "+sex);
                }
            }
        }
    }
}
