import static org.lwjgl.opengl.GL32C.*;
import java.util.*;
import java.nio.file.*;
import java.awt.image.BufferedImage;
import java.util.zip.ZipFile;
import java.io.*;
import javax.imageio.ImageIO;

/** A/B replay using stock shader or V5 shader on identical baked inputs. */
class GuardCheck extends BodyCheck {
    static void check(Path dir)throws Exception{
        Path rig=dir.resolveSibling("split");
        glViewport(0,0,N,N);
        glClearColor(.115f,.14f,.20f,1);
        glUniform3f(u("Light0_Direction"),-.4f,.8f,.52f);
        glUniform3f(u("Light1_Direction"),.6f,.25f,-.52f);
        int[] seq=new int[6*100];
        for(int i=0;i<seq.length;i++)seq[i]=4*(i/6)+new int[]{0,1,2,2,3,0}[i%6];
        glBufferData(GL_ELEMENT_ARRAY_BUFFER,seq,GL_STATIC_DRAW);
        try(var client=new ZipFile(System.getProperty("client"));
            var pack=new ZipFile(System.getProperty("armor",rig.resolve("AshenRoyalRegalia.zip").toString()));
            var sheet=new ZipFile(rig.resolve("V5-wear-local.zip").toFile());
            var nativePack=new ZipFile(System.getProperty("base"))){
            Batch skin=load(rig,sheet,"slim","minecraft/textures/entity/player/slim/kai",".*");
            for(String key:List.of("iron","diamond","gold","netherite","t2","original","t1")){
                boolean vanilla=!Set.of("t2","original","t1").contains(key);
                var z=vanilla?client:key.equals("original")?nativePack:pack;
                String root=(vanilla?"minecraft":"ashen")+"/textures/entity/equipment/humanoid";
                String path=vanilla?"/"+key:"/sentinel/human_vanguard_"+(key.equals("t2")?"t2":"t1");
                Batch in=load(rig,z,"inner",root+"_leggings"+path,"body|.*_leg");
                Batch out=load(rig,z,"outer",root+path,".*");
                for(int factor=0;factor<=4;factor++){
                    boolean gui=factor>0;
                    float unit=2f*factor/N;
                    if(!gui&&key.equals("original"))continue;
                    glUniformMatrix4fv(u("ModelViewMat"),false,gui?
                        new float[]{30,0,0,0,0,-30,0,0,0,0,30,0,160,120,170,1}:
                        new float[]{1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1});
                    glUniformMatrix4fv(u("ProjMat"),false,gui?
                        new float[]{unit,0,0,0,0,-unit,0,0,0,0,-.001f,0,-160*unit,120*unit,0,1}:
                        new float[]{2.96f,0,0,0,0,2.96f,0,0,0,0,-1.002f,-1,0,0,-.2f,0});
                    String name=key+(gui?"-gui"+factor:"-world");
                    var img=new BufferedImage(N*3,N,BufferedImage.TYPE_INT_RGB);
                    try(var stream=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(dir.resolve(name+".data"))))){
                        for(int i=0;i<6;i++){
                            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                            for(Batch b:List.of(skin,in,out))draw(b,Math.PI*i/3,i==0?0:.25);
                            int[] rgb=new int[N*N];
                            float[] depth=new float[N*N];
                            glReadPixels(0,0,N,N,GL_RGBA,GL_UNSIGNED_BYTE,rgb);
                            glReadPixels(0,0,N,N,GL_DEPTH_COMPONENT,GL_FLOAT,depth);
                            if(glGetError()!=0)throw new AssertionError("GL");
                            int hits=0;
                            for(int j=0;j<rgb.length;j++){
                                if(depth[j]<1)hits++;
                                stream.writeInt(rgb[j]);stream.writeFloat(depth[j]);
                                if(i==0||i==1||i==3)img.setRGB((i==3?2:i)*N+j%N,N-1-j/N,Integer.reverseBytes(rgb[j])>>>8);
                            }
                            if(hits<(gui?500*factor*factor:7000))throw new AssertionError("empty "+name);
                        }
                    }
                    ImageIO.write(img,"png",dir.resolve(name+".png").toFile());
                }
            }
        }
    }
}
