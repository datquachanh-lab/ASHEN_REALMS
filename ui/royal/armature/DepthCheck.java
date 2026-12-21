import static org.lwjgl.opengl.GL32C.*;
import static java.lang.Math.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import java.io.*;

class DepthCheck extends BodyCheck {
    static int program() {
        int prog=glCreateProgram();
        for(int stage:new int[]{GL_VERTEX_SHADER,GL_FRAGMENT_SHADER}){
            int shader=glCreateShader(stage);
            glShaderSource(shader,stage==GL_VERTEX_SHADER?"""
                #version 150
                uniform samplerBuffer cells;
                uniform vec4 camera;
                uniform mat4 projection;
                void main(){
                    vec4 c=texelFetch(cells,gl_InstanceID);
                    vec3 v=c.xyz+c.w*(2.*vec3(gl_VertexID&1,(gl_VertexID>>1)&1,(gl_VertexID>>2)&1)-1.);
                    v.xz=mat2(camera.x,-camera.y,camera.y,camera.x)*v.xz;
                    gl_Position=projection*vec4(v-vec3(0.,camera.z,camera.w),1.);
                }
                """:"#version 150\nout vec4 f;void main(){f=vec4(1.);}");
            glCompileShader(shader);
            if(glGetShaderi(shader,GL_COMPILE_STATUS)==0)throw new AssertionError(glGetShaderInfoLog(shader));
            glAttachShader(prog,shader);
        }
        glLinkProgram(prog);
        if(glGetProgrami(prog,GL_LINK_STATUS)==0)throw new AssertionError(glGetProgramInfoLog(prog));
        return prog;
    }
    static float[] depth(){
        float[] d=new float[N*N];
        glReadPixels(0,0,N,N,GL_DEPTH_COMPONENT,GL_FLOAT,d);
        if(glGetError()!=0)throw new AssertionError("GL error");
        return d;
    }
    static void check(Path dir)throws Exception {
        glDisable(GL_CULL_FACE);
        glViewport(0,0,N,N);
        int mainVao=glGetInteger(GL_VERTEX_ARRAY_BINDING);
        int[] seq=new int[6*100];
        for(int i=0;i<seq.length;i++)seq[i]=4*(i/6)+new int[]{0,1,2,2,3,0}[i%6];
        glBufferData(GL_ELEMENT_ARRAY_BUFFER,seq,GL_STATIC_DRAW);
        int ref=program(),vao=glGenVertexArrays();
        glBindVertexArray(vao);
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,glGenBuffers());
        glBufferData(GL_ELEMENT_ARRAY_BUFFER,new int[]{0,1,3,3,2,0,4,5,7,7,6,4,0,2,6,6,4,0,1,3,7,7,5,1,0,1,5,5,4,0,2,3,7,7,6,2},GL_STATIC_DRAW);
        Path geometry=Path.of(System.getProperty("geometry",dir.toString()));
        byte[] bytes=Files.readAllBytes(geometry.resolve("cubes.bin"));
        int cells=glGenBuffers();
        glBindBuffer(GL_TEXTURE_BUFFER,cells);
        glBufferData(GL_TEXTURE_BUFFER,ByteBuffer.allocateDirect(bytes.length).put(bytes).flip(),GL_STATIC_DRAW);
        glBindTexture(GL_TEXTURE_BUFFER,glGenTextures());
        glTexBuffer(GL_TEXTURE_BUFFER,GL_RGBA32F,cells);
        float f=(float)(1/tan(toRadians(Integer.getInteger("fov",70)*.5)));
        float[] proj={Boolean.getBoolean("wide")?f*9/16:f,0,0,0,0,f,0,0,0,0,-1.001f,-1,0,0,-.10005f,0};
        glUseProgram(ref);
        glUniformMatrix4fv(glGetUniformLocation(ref,"projection"),false,proj);
        glUseProgram(p);
        glUniformMatrix4fv(u("ProjMat"),false,proj);
        try(var z=new ZipFile(System.getProperty("armor",geometry.resolve("AshenRoyalRegalia.zip").toString()));
            var log=Files.newBufferedWriter(dir.resolve("depth"+Integer.getInteger("fov",70)+(Boolean.getBoolean("wide")?"-wide":"")+".csv"))){
            String base="ashen/textures/entity/equipment/humanoid",path="/sentinel/human_vanguard_t1";
            var outer=load(dir.resolveSibling("split"),z,"outer",base+path,".*");
            var inner=load(dir.resolveSibling("split"),z,"inner",base+"_leggings"+path,".*_leg|body");
            log.write("distance,yaw,visible,missing,extra,depth_error\n");
            for(float d:new float[]{4,2,1,.7f,.5f,.42f,.37f,.31f,.26f,.2f,.14f}){
                int misses=0,extras=0,deltas=0,total=0;
                for(int i=0;i<8;i++){
                    double yaw=PI*i/4;
                    glUseProgram(ref);glBindVertexArray(vao);
                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                    glUniform4f(glGetUniformLocation(ref,"camera"),(float)cos(yaw),(float)sin(yaw),.62f,d);
                    glDrawElementsInstanced(GL_TRIANGLES,36,GL_UNSIGNED_INT,0L,bytes.length/16);
                    float[] a=depth();
                    glUseProgram(p);glBindVertexArray(mainVao);
                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
                    glUniformMatrix4fv(u("ModelViewMat"),false,new float[]{1,0,0,0,0,1,0,0,0,0,1,0,0,-.62f,4-d,1});
                    draw(inner,yaw,0);draw(outer,yaw,0);
                    float[] b=depth();
                    if((d==.31f || d==.5f)&&(i==0 || i==2) && !Boolean.getBoolean("wide") && Integer.getInteger("fov",70)==70) {
                        int[] rgb=new int[N*N];
                        glReadPixels(0,0,N,N,GL_RGBA,GL_UNSIGNED_BYTE,rgb);
                        var shot=new java.awt.image.BufferedImage(N,N,java.awt.image.BufferedImage.TYPE_INT_RGB);
                        for(int j=0;j<rgb.length;j++)shot.setRGB(j%N,N-1-j/N,b[j]==1?0x1D2433:Integer.reverseBytes(rgb[j])>>>8);
                        javax.imageio.ImageIO.write(shot,"png",dir.resolve("close-"+d+"-"+i+".png").toFile());
                    }
                    if(d==.5f && i==2){
                        var raw=ByteBuffer.allocate(8*a.length).order(ByteOrder.LITTLE_ENDIAN);
                        raw.asFloatBuffer().put(a).put(b);
                        Files.write(dir.resolve("side.raw"),raw.array());
                    }
                    int m=0,e=0,zerr=0,t=0;
                    for(int j=0;j<a.length;j++){
                        if(a[j]<1)t++;
                        if(a[j]<1&&b[j]==1)m++;
                        if(a[j]==1&&b[j]<1)e++;
                        if(a[j]<1&&b[j]<1&&abs(.050025/(1.0005-a[j])-.050025/(1.0005-b[j]))>.002)zerr++;
                    }
                    if(t==0)throw new AssertionError("No reference pixels");
                    log.write(d+","+i*45+","+t+","+m+","+e+","+zerr+"\n");
                    misses+=m;extras+=e;deltas+=zerr;total+=t;
                }
                System.out.printf("%.2f visible %d missing %d extra %d depth %d%n",d,total,misses,extras,deltas);
            }
        }
    }
}
