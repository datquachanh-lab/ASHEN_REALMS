import static org.lwjgl.opengl.GL33C.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.nio.file.*;
import java.io.*;
import java.security.MessageDigest;
import java.nio.ByteBuffer;

/** GPU interval includes draw submission gaps. No claim about client FPS. */
class AtlasTiming extends MotionCheck {
    static void check(Path dir,Map<Integer,Map<String,double[]>> frames)throws Exception {
        var geom=dir.resolveSibling("split");
        int query=glGenQueries();
        System.out.println(glGetString(GL_RENDERER));
        try(var z=new ZipFile(dir.resolve("AshenRoyalRegalia.zip").toFile());
            var skins=new ZipFile(dir.resolve("skin.zip").toFile());
            var log=new PrintWriter(Files.newBufferedWriter(dir.getParent().resolve(System.getProperty("timing")+".csv")))){
            log.println("key,frame,pass,ns,hash");
            var hash=MessageDigest.getInstance("SHA-256");
            var bytes=ByteBuffer.allocate(N*N*4);
            for(String key:new String[]{"human_vanguard_t1","seraphim_vanguard_t7","umbrakin_arcanist_t7","drakari_ranger_t7","dwarf_warden_t4"}){
                boolean slim=key.startsWith("umbrakin")||key.startsWith("drakari");
                String form=slim?"slim":"classic";
                String skin=key.substring(0,key.length()-3)+(slim?"_FEMALE_slim":"_MALE_classic");
                var body=load(geom,skins,form,skin,".*");
                String eq="ashen/textures/entity/equipment/humanoid";
                var in=load(geom,z,"inner",eq+"_leggings/sentinel/"+key,"body|.*_leg");
                var out=load(geom,z,"outer",eq+"/sentinel/"+key,".*");
                for(int i=0;i<360;i+=15){
                    var f=frames.get(i);
                    double angle=i*Math.PI/180.;
                    var b=pose(body,f,form,.05,angle);
                    var a=pose(in,f,"inner",.05,angle);
                    var c=pose(out,f,"outer",.05,angle);
                    for(int pass=-1;pass<4;pass++){
                        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                        draw(b,0,0);
                        glBeginQuery(GL_TIME_ELAPSED,query);
                        draw(a,0,0);
                        draw(c,0,0);
                        glEndQuery(GL_TIME_ELAPSED);
                        long ns=glGetQueryObjectui64(query,GL_QUERY_RESULT);
                        if(ns<=0 || glGetError()!=0)throw new AssertionError(key);
                        if(pass<0)continue;
                        String digest="";
                        if(pass==0){
                            glReadPixels(0,0,N,N,GL_RGBA,GL_UNSIGNED_BYTE,HouseView.buf);
                            bytes.asIntBuffer().put(HouseView.buf);
                            digest=HexFormat.of().formatHex(hash.digest(bytes.array()));
                        }
                        log.println(key+","+i+","+pass+","+ns+","+digest);
                    }
                }
                glDeleteTextures(body.texture());glDeleteTextures(in.texture());glDeleteTextures(out.texture());
            }
            if(log.checkError())throw new IOException();
        }
        glDeleteQueries(query);
    }
}
