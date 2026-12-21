import static org.lwjgl.opengl.GL32C.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.awt.image.BufferedImage;
import java.io.*;
import javax.imageio.ImageIO;

/** Replay one worn slot change per frame. Does not perform a gameplay transaction. */
class MixedView extends MotionCheck {
    static Batch part(Batch source,String pattern) {
        var vertices=source.vertices().stream().filter(v->v.part().matches(pattern)).toList();
        if(vertices.isEmpty()) throw new AssertionError(pattern);
        return new Batch(vertices,source.texture());
    }
    static void check(Path dir,Map<Integer,Map<String,double[]>> frames)throws Exception{
        var dest=Files.createDirectories(dir.resolve("mixed"));
        Path geom=dir.resolveSibling("split");
        String eq="ashen/textures/entity/equipment/humanoid";
        String[] names={"head","chest","legs","boots"};
        int[] buf=new int[N*N],prev=new int[N*N];
        try(var z=new ZipFile(dir.resolve("AshenRoyalRegalia.zip").toFile());
            var skins=new ZipFile(dir.resolve("skin.zip").toFile());
            var log=new PrintWriter(Files.newBufferedWriter(dest.resolve("mixed.csv")))){
            log.println("id,sex,shape,frame,step,slot,head,chest,legs,boots,changedPixels");
            for(String race:HouseView.races)for(String role:HouseView.roles){
                String id=race+"_"+role;
                Batch[][] gear=new Batch[7][4];
                for(int i=0;i<7;i++){
                    String key="/sentinel/"+id+"_t"+(i+1);
                    var shell=load(geom,z,"outer",eq+key,".*");
                    gear[i][0]=part(shell,"head");
                    gear[i][1]=part(shell,"body|.*_arm");
                    gear[i][2]=load(geom,z,"inner",eq+"_leggings"+key,"body|.*_leg");
                    gear[i][3]=part(shell,".*_leg");
                }
                for(String sex:new String[]{"MALE","FEMALE"}){
                    String shape=sex.equals("MALE")?"classic":"slim";
                    var skin=load(geom,skins,shape,id+"_"+sex+"_"+shape,".*");
                    for(int f:new int[]{0,1}){
                        double yaw=f==0?.1:Math.PI;
                        var frame=frames.get(f);
                        var human=pose(skin,frame,shape,.05,yaw);
                        int[] tiers={1,1,1,1};
                        var board=new BufferedImage(5*180,330,BufferedImage.TYPE_INT_RGB);
                        var g=board.createGraphics();Reel.smooth(g);
                        g.setColor(new java.awt.Color(10,15,28));g.fillRect(0,0,900,330);
                        for(int step=0;step<=24;step++){
                            int slot=(step+3)%4;
                            if(step>0)tiers[slot]++;
                            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                            draw(human,0,0);
                            for(int s:new int[]{2,3,1,0})
                                draw(pose(gear[tiers[s]-1][s],frame,s==2?"inner":"outer",.05,yaw),0,0);
                            glReadPixels(0,0,N,N,GL_RGBA,GL_UNSIGNED_BYTE,buf);
                            if(glGetError()!=0)throw new AssertionError(id);
                            int changed=0;
                            for(int i=0;i<buf.length;i++)if(((prev[i]^buf[i])&0xffffff)!=0)changed++;
                            System.arraycopy(buf,0,prev,0,buf.length);
                            if(step>0)log.println(id+","+sex+","+shape+","+f+","+step+","+names[slot]+","+tiers[0]+","+tiers[1]+","+tiers[2]+","+tiers[3]+","+changed);
                            if(step>=20){
                                int x=(step-20)*180;
                                var img=new BufferedImage(N,N,BufferedImage.TYPE_INT_RGB);
                                for(int i=0;i<buf.length;i++)img.setRGB(i%N,N-1-i/N,Integer.reverseBytes(buf[i])>>>8);
                                g.drawImage(img,x,0,x+180,294,70,13,250,307,null);
                                Reel.label(g,step==20?"T6":names[slot]+" +1",x+90,313,14,Reel.GOLD,false);
                            }
                        }
                        g.dispose();
                        ImageIO.write(board,"png",dest.resolve(id+"_"+sex+"_"+f+".png").toFile());
                    }
                    glDeleteTextures(skin.texture());
                }
                for(var tier:gear){glDeleteTextures(tier[0].texture());glDeleteTextures(tier[2].texture());}
                log.flush();System.out.println(id);
            }
            if(log.checkError())throw new IOException("mixed.csv");
        }
    }
}
