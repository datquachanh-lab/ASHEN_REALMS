import static org.lwjgl.opengl.GL32C.*;
import static java.lang.Math.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.nio.*;
import java.nio.file.*;

/** Replay client model buffers in an offscreen context, with synthetic poses. */
class BodyCheck extends ArmCheck {
    static final int W=384,H=480;
    record Vertex(String part, float[] data){}
    record Batch(List<Vertex> vertices,int texture){}
    static Batch load(Path dir,ZipFile zip,String mesh,String tex,String parts)throws Exception{
        List<Vertex> points=new ArrayList<>();
        for(String line:Files.readAllLines(dir.resolve(mesh+".tsv"))){
            String[] tokens=line.split(" ");
            if(!tokens[0].matches(parts))continue;
            float[] v=new float[11];
            for(int i=0;i<11;i++)v[i]=Float.parseFloat(tokens[i+1]);
            points.add(new Vertex(tokens[0],v));
        }
        BufferedImage im=ImageIO.read(zip.getInputStream(zip.getEntry("assets/"+tex+".png")));
        int w=im.getWidth(),h=im.getHeight();
        ByteBuffer data=ByteBuffer.allocateDirect(w*h*4);
        for(int i=0;i<w*h;i++){
            int rgb=im.getRGB(i%w,i/w);
            data.put((byte)(rgb>>16)).put((byte)(rgb>>8)).put((byte)rgb).put((byte)(rgb>>24));
        }
        data.flip();
        int id=glGenTextures();
        glBindTexture(GL_TEXTURE_2D,id);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,w,h,0,GL_RGBA,GL_UNSIGNED_BYTE,data);
        if(Boolean.getBoolean("shuffle")){
            // Preserve the native four corners but vary the starting quad and face order.
            var quads=new ArrayList<List<Vertex>>();
            for(int j=0;j<points.size();j+=4)quads.add(points.subList(j,j+4));
            Collections.shuffle(quads,new Random(46573L+points.size()));
            points=new ArrayList<>();
            for(var quad:quads)points.addAll(quad);
        }
        return new Batch(points,id);
    }
    static void draw(Batch b,double yaw,double step){
        glBindTexture(GL_TEXTURE_2D,b.texture);
        int size=b.vertices.size();
        float[] pos=new float[size*3],uv=new float[size*2],normal=new float[size*3];
        int idx=0;
        for(Vertex v:b.vertices){
            float[] f=v.data;
            double angle=v.part.endsWith("_arm")?(step==.15?1.46:step):v.part.endsWith("_leg")?-step:0;
            if(v.part.startsWith("right"))angle=-angle;
            for(int n=0;n<=1;n++){
                int offset=n==0?3:8;
                double x=f[offset],y=-f[offset+1],z=-f[offset+2];
                double y1=y*cos(angle)-z*sin(angle),z1=y*sin(angle)+z*cos(angle);
                if(n==0){x+=f[0];y1+=8-f[1];z1-=f[2];}
                double scale=n==0?1./16:1;
                float[] a=n==0?pos:normal;
                a[idx*3]=(float)(scale*(x*cos(yaw)+z1*sin(yaw)));
                a[idx*3+1]=(float)(scale*y1);
                a[idx*3+2]=(float)(scale*(-x*sin(yaw)+z1*cos(yaw))-(n==0?4:0));
            }
            uv[idx*2]=f[6];uv[idx*2+1]=f[7];idx++;
        }
        bind("UV0",2,uv);bind("Position",3,pos);bind("Normal",3,normal);
        glDrawElements(GL_TRIANGLES,size*6/4,GL_UNSIGNED_INT,0L);
    }
    static Batch only(Batch src,String regex){
        return new Batch(src.vertices.stream().filter(v->v.part.matches(regex)).toList(),src.texture);
    }
    static void combinations(List<Batch> batches,String form,Path dir)throws Exception{
        var hash=java.security.MessageDigest.getInstance("SHA-256");
        Batch outer=batches.get(2);
        List<Batch> layers=List.of(only(outer,"head"),only(outer,"body|.*_arm"),batches.get(1),only(outer,".*_leg"));
        for(int i=0;i<3;i++){
            double yaw=new double[]{0,.72,PI}[i];
            Map<Integer,Integer> results=new HashMap<>();
            int[] baseline=null;
            int[][] singles=new int[4][];
            for(int mask=0;mask<16;mask++){
                glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                draw(batches.getFirst(),yaw,.42);
                for(int k=0;k<4;k++)if((mask&(1<<k))!=0)draw(layers.get(k),yaw,.42);
                int[] pixels=new int[W*H];
                glReadPixels(0,0,W,H,GL_RGBA,GL_UNSIGNED_BYTE,pixels);
                for(int px:pixels){hash.update((byte)px);hash.update((byte)(px>>>8));hash.update((byte)(px>>>16));hash.update((byte)(px>>>24));}
                if(glGetError()!=0)throw new AssertionError();
                Integer other=results.put(Arrays.hashCode(pixels),mask);
                if(other!=null){
                    if(i!=2 || (other^mask)!=4 || (mask&2)==0)throw new AssertionError("unexplained collision");
                    int query=glGenQueries();
                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                    draw(layers.get(1),yaw,.42);
                    glBeginQuery(GL_SAMPLES_PASSED,query);
                    draw(layers.get(2),yaw,.42);
                    glEndQuery(GL_SAMPLES_PASSED);
                    int covered=glGetQueryObjecti(query,GL_QUERY_RESULT);
                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                    glBeginQuery(GL_SAMPLES_PASSED,query);
                    draw(layers.get(2),yaw,.42);
                    glEndQuery(GL_SAMPLES_PASSED);
                    int uncovered=glGetQueryObjecti(query,GL_QUERY_RESULT);
                    glDeleteQueries(query);
                    if(covered!=0||uncovered<1000)throw new AssertionError("depth check "+covered+"/"+uncovered);
                    System.out.println("rear masks "+other+" "+mask+" leggings visible samples with/without chest "+covered+"/"+uncovered);
                }
                if(mask==0)baseline=pixels;
                else if(Integer.bitCount(mask)==1)singles[Integer.numberOfTrailingZeros(mask)]=pixels;
                else for(int j=0;j<pixels.length;j++){
                    if(baseline[j]==pixels[j])continue;
                    boolean known=false;
                    for(int k=0;k<4;k++)if((mask&(1<<k))!=0 && singles[k][j]==pixels[j])known=true;
                    if(!known)throw new AssertionError("foreign pixel at "+j+" mask "+mask);
                }
            }
            System.out.println(form+" view "+i+" unique equipment states "+results.size());
        }
        Files.writeString(dir.resolve(form+"-frames.sha256"),HexFormat.of().formatHex(hash.digest()));
    }
    static void timing(Path dir,String form,List<Batch> batches)throws Exception{
        if(!org.lwjgl.opengl.GL.getCapabilities().GL_ARB_timer_query)throw new AssertionError("GPU timer unavailable");
        int[] ids=new int[72];
        int total=0;
        for(Batch b:batches)total+=b.vertices.size();
        // Reuse buffer objects in timed draws. Count the texture fetches, fragment and vertex transforms,
        // and depth writes, without charging shader compilation, CPU vertex preparation or readback.
        int[][] vaos=new int[12][3];
        for(int i=0;i<12;i++){
            for(int j=0;j<3;j++){
                glBindVertexArray(vaos[i][j]=glGenVertexArrays());
                glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,glGenBuffers());
                int[] seq=new int[6*total/4];
                for(int k=0;k<seq.length;k++)seq[k]=k/6*4+new int[]{0,1,2,2,3,0}[k%6];
                glBufferData(GL_ELEMENT_ARRAY_BUFFER,seq,GL_STATIC_DRAW);
                draw(batches.get(j),i*PI/6,.71*sin(i*PI/3));
            }
        }
        glFinish();
        for(int i=0;i<ids.length;i++){
            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
            ids[i]=glGenQueries();
            glBeginQuery(org.lwjgl.opengl.ARBTimerQuery.GL_TIME_ELAPSED,ids[i]);
            for(int j=0;j<3;j++){
                glBindVertexArray(vaos[i%12][j]);
                glBindTexture(GL_TEXTURE_2D,batches.get(j).texture);
                glDrawElements(GL_TRIANGLES,batches.get(j).vertices.size()*6/4,GL_UNSIGNED_INT,0L);
            }
            glEndQuery(org.lwjgl.opengl.ARBTimerQuery.GL_TIME_ELAPSED);
        }
        long[] ns=new long[60];
        for(int i=0;i<ids.length;i++){
            long t=org.lwjgl.opengl.ARBTimerQuery.glGetQueryObjectui64(ids[i],GL_QUERY_RESULT);
            glDeleteQueries(ids[i]);
            if(i>=12)ns[i-12]=t;
        }
        if(glGetError()!=0)throw new AssertionError("GL timing");
        Files.writeString(dir.resolve(form+"-timing.txt"),glGetString(GL_RENDERER)+"\n"+Arrays.toString(ns));
        Arrays.sort(ns);
        System.out.printf(Locale.ROOT,"%s GPU p50 %.4f ms p95 %.4f ms%n",form,ns[29]*1e-6,ns[56]*1e-6);
    }
    static void check(Path dir)throws Exception{
        int fb=glGenFramebuffers();glBindFramebuffer(GL_FRAMEBUFFER,fb);
        for(int i=0;i<2;i++){
            int rb=glGenRenderbuffers();glBindRenderbuffer(GL_RENDERBUFFER,rb);
            glRenderbufferStorage(GL_RENDERBUFFER,i==0?GL_RGBA8:GL_DEPTH_COMPONENT24,W,H);
            glFramebufferRenderbuffer(GL_FRAMEBUFFER,i==0?GL_COLOR_ATTACHMENT0:GL_DEPTH_ATTACHMENT,GL_RENDERBUFFER,rb);
        }
        if(glCheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE)throw new AssertionError();
        glViewport(0,0,W,H);glClearColor(.115f,.14f,.20f,1);
        glUniformMatrix4fv(u("ProjMat"),false,new float[]{2.96f*H/W,0,0,0,0,2.96f,0,0,0,0,-1.002f,-1,0,0,-.2f,0});
        glUniform3f(u("Light0_Direction"),-.4f,.8f,.52f);glUniform3f(u("Light1_Direction"),.6f,.25f,-.52f);
        int[] seq=new int[6*100];
        for(int i=0;i<seq.length;i++)seq[i]=4*(i/6)+new int[]{0,1,2,2,3,0}[i%6];
        glBufferData(GL_ELEMENT_ARRAY_BUFFER,seq,GL_STATIC_DRAW);
        try(ZipFile zip=new ZipFile(dir.resolve("V5-wear-local.zip").toFile())){
            String eq="ashen/textures/entity/equipment/humanoid",key="/sentinel/human_vanguard_t1";
            String skin="minecraft/textures/entity/player/slim/kai";
            for(String form:new String[]{"slim","classic"}){
                List<Batch> batches=List.of(load(dir,zip,form,skin,".*"),
                        load(dir,zip,"inner",eq+"_leggings"+key,"body|.*_leg"),
                        load(dir,zip,"outer",eq+key,".*"));
                if(Boolean.getBoolean("motion")){MotionCheck.render(dir,batches,form);continue;}
                boolean bare=Boolean.getBoolean("skin");
                if(bare)batches=batches.subList(0,1);else combinations(batches,form,dir);
                BufferedImage sheet=new BufferedImage(3*W,2*H,BufferedImage.TYPE_INT_RGB);
                for(int i=0;i<6;i++){
                    double yaw=new double[]{0,.64,1.56,PI,-.65,-.15}[i],step=new double[]{0,.59,-.77,0,-.39,.15}[i];
                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                    for(Batch b:batches)draw(b,yaw,step);
                    int[] pix=new int[W*H];
                    glReadPixels(0,0,W,H,GL_RGBA,GL_UNSIGNED_BYTE,pix);
                    if(glGetError()!=0)throw new AssertionError();
                    for(int j=0;j<pix.length;j++)sheet.setRGB(i%3*W+j%W,i/3*H+H-1-j/W,Integer.reverseBytes(pix[j])>>>8);
                }
                if(Boolean.getBoolean("timing"))timing(dir,form,batches);
                ImageIO.write(sheet,"png",dir.resolve((bare?(Boolean.getBoolean("shuffle")?"shuffled-skin-":"skin-"):"wear-")+form+".png").toFile());
            }
        }
    }
}

