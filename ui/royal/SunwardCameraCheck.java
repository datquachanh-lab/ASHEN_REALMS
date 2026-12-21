import static org.lwjgl.glfw.GLFW.*;
import static org.lwjgl.opengl.GL32C.*;
import org.lwjgl.opengl.GL;
import java.nio.file.*;

class SunwardCameraCheck {
    static int shader(int type, Path path, String defines) throws Exception {
        int id=glCreateShader(type);
        glShaderSource(id,Files.readString(path).replace("#version 150","#version 150\n"+defines.replace(';','\n')));
        glCompileShader(id);
        if(glGetShaderi(id,GL_COMPILE_STATUS)==0)throw new AssertionError(glGetShaderInfoLog(id));
        return id;
    }
    static void point(int p,String name,float x,float y,float z,float w){
        int loc=glGetAttribLocation(p,name);
        if(loc>=0)glVertexAttrib4f(loc,x,y,z,w);
    }
    static void pixel(int p,float z,boolean perspective,int r,int g,int b,boolean visible) {
        glUniformMatrix4fv(glGetUniformLocation(p,"ProjMat"),false,new float[]{
            1,0,0,0, 0,1,0,0, 0,0,0,perspective?-1:0, 0,0,0,perspective?0:1});
        point(p,"Position",0,0,-z,1);
        point(p,"Color",r/255f,g/255f,b/255f,1);
        glClear(GL_COLOR_BUFFER_BIT);
        glDrawArrays(GL_POINTS,0,1);
        float[] rgba=new float[4];
        glReadPixels(4,4,1,1,GL_RGBA,GL_FLOAT,rgba);
        int error=glGetError();
        if(error!=0 || (rgba[3]>.9f)!=visible || visible && rgba[0]<.1)
            throw new AssertionError(z+" color "+r+" GL "+error+" pixel "+java.util.Arrays.toString(rgba));
    }
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]);
        if(!glfwInit())throw new IllegalStateException();
        glfwWindowHint(GLFW_VISIBLE,GLFW_FALSE);
        glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR,3);
        glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR,2);
        glfwWindowHint(GLFW_OPENGL_PROFILE,GLFW_OPENGL_CORE_PROFILE);
        long w=glfwCreateWindow(9,9,"Offscreen shader check",0,0);
        if(w==0)throw new IllegalStateException();
        try {
            glfwMakeContextCurrent(w);GL.createCapabilities();
            glBindVertexArray(glGenVertexArrays());
            int fb=glGenFramebuffers();glBindFramebuffer(GL_FRAMEBUFFER,fb);
            int rb=glGenRenderbuffers();glBindRenderbuffer(GL_RENDERBUFFER,rb);
            glRenderbufferStorage(GL_RENDERBUFFER,GL_RGBA8,9,9);
            glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_RENDERBUFFER,rb);
            if(glCheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE)throw new AssertionError();
            glViewport(0,0,9,9);
            glBindTexture(GL_TEXTURE_2D,glGenTextures());
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,new int[]{-1});
            int n=0;
            for(String line:Files.readAllLines(dir.resolve("variants.txt"))){
                String[] s=line.split("[|]",-1);
                int p=glCreateProgram();
                glAttachShader(p,shader(GL_VERTEX_SHADER,dir.resolve(s[0]+".vsh"),s[1]));
                glAttachShader(p,shader(GL_FRAGMENT_SHADER,dir.resolve(s[0]+".fsh"),s[1]));
                glLinkProgram(p);
                if(glGetProgrami(p,GL_LINK_STATUS)==0)throw new AssertionError(glGetProgramInfoLog(p));
                glUseProgram(p);
                glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewMat"),false,new float[]{1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1});
                glUniform4f(glGetUniformLocation(p,"ColorModulator"),1,1,1,1);
                glUniform1f(glGetUniformLocation(p,"FogStart"),50);
                glUniform1f(glGetUniformLocation(p,"FogEnd"),60);
                for(String a:new String[]{"UV1","UV2"}){
                    int loc=glGetAttribLocation(p,a);
                    if(loc>=0) glVertexAttribI2i(loc,0,0);
                }
                pixel(p,.1f,true,241,253,247,false);
                pixel(p,.84f,true,241,253,247,false);
                pixel(p,.86f,true,241,253,247,true);
                pixel(p,4f,true,241,253,247,true);
                pixel(p,.1f,false,241,253,247,true);
                pixel(p,.1f,true,255,255,255,true);
                pixel(p,.1f,true,241,253,246,true);
                n++;
                glDeleteProgram(p);
            }
            if(n<2) throw new AssertionError();
            String result="GL "+glGetString(GL_VERSION)+" / "+n+" programs / "+7*n+" pixel checks PASS";
            Files.writeString(dir.resolve("gpu.txt"),result);
            System.out.println(result);
        } finally {glfwDestroyWindow(w);glfwTerminate();}
    }
}
