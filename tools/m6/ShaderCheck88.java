import java.nio.file.*;
import static org.lwjgl.glfw.GLFW.*;
import static org.lwjgl.opengl.GL20.*;
import static org.lwjgl.opengl.GL30.*;
import org.lwjgl.opengl.GL;

/** Hidden local GL context, no game, network or player session. */
class ShaderCheck88 {
    static int shader(int type,String ext)throws Exception{
        var source=Files.readString(Path.of("rendertype_text."+ext)).replaceAll("(?m)^#version 150\\s*$","");
        int handle=glCreateShader(type);
        glShaderSource(handle,"#version 150\n"+source);
        glCompileShader(handle);
        if(glGetShaderi(handle,GL_COMPILE_STATUS)==0)throw new IllegalStateException(glGetShaderInfoLog(handle));
        return handle;
    }
    static void verifyMap(int p){
        glUseProgram(p);
        glViewport(0,0,320,180);
        glBindVertexArray(glGenVertexArrays());
        int uv=glGetAttribLocation(p,"UV0");
        glBindBuffer(GL_ARRAY_BUFFER,glGenBuffers());
        glBufferData(GL_ARRAY_BUFFER,new float[]{0,1,1,1,1,0,0,0},GL_STATIC_DRAW);
        glEnableVertexAttribArray(uv);
        glVertexAttribPointer(uv,2,GL_FLOAT,false,0,0L);
        glVertexAttrib4f(glGetAttribLocation(p,"Color"),1,1,1,1);
        glVertexAttribI2i(glGetAttribLocation(p,"UV2"),0,0);
        glUniformMatrix4fv(glGetUniformLocation(p,"ProjMat"),false,
            new float[]{1/160f,0,0,0,0,-1/90f,0,0,0,0,1,0,-1,1,0,1});
        glUniformMatrix4fv(glGetUniformLocation(p,"ModelViewMat"),false,
            new float[]{1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1});
        glUniform4f(glGetUniformLocation(p,"ColorModulator"),1,1,1,1);
        glUniform1f(glGetUniformLocation(p,"FogStart"),100);
        glUniform1f(glGetUniformLocation(p,"FogEnd"),200);
        glBindTexture(GL_TEXTURE_2D,glGenTextures());
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
        var pixels=org.lwjgl.BufferUtils.createByteBuffer(128*128*4);
        for(int i=0;i<128*128;i++)pixels.putInt(-1);
        int offset=0;
        for(int rgb:new int[]{0xff0000,0x597d27,0x3737dc,0x5e2872}){
            for(int shift:new int[]{16,8,0})pixels.put(offset++,(byte)(rgb>>shift));
            offset++;
        }
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,128,128,0,GL_RGBA,GL_UNSIGNED_BYTE,pixels.flip());
        glClearColor(0,0,0,1);
        glClear(GL_COLOR_BUFFER_BIT);
        glDrawArrays(GL_TRIANGLE_FAN,0,4);
        var output=org.lwjgl.BufferUtils.createByteBuffer(320*180*4);
        glReadPixels(0,0,320,180,GL_RGBA,GL_UNSIGNED_BYTE,output);
        int count=0;
        for(int y=0;y<180;y++)for(int x=0;x<320;x++){
            boolean lit=output.get(4*((179-y)*320+x))!=0;
            if(lit)count++;
            double d=Math.hypot(x+.5-51.3359375,y+.5-51.3359375);
            if((d<42 && !lit)||(d>43 && lit))throw new AssertionError("Unexpected mask "+x+","+y);
        }
        if(glGetError()!=GL_NO_ERROR)throw new AssertionError("GL error");
        System.out.println("Synthetic round map upper left, 320x180, lit pixels="+count);
    }
    public static void main(String[] args)throws Exception{
        if(!glfwInit())throw new IllegalStateException("No GLFW");
        try{
            glfwWindowHint(GLFW_VISIBLE,GLFW_FALSE);
            glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR,3);
            glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR,2);
            glfwWindowHint(GLFW_OPENGL_PROFILE,GLFW_OPENGL_CORE_PROFILE);
            long window=glfwCreateWindow(320,180,"Shader QA",0,0);
            if(window==0)throw new IllegalStateException("No GL 3.2");
            glfwMakeContextCurrent(window);
            GL.createCapabilities();
            int p=glCreateProgram();
            glAttachShader(p,shader(GL_VERTEX_SHADER,"vsh"));
            glAttachShader(p,shader(GL_FRAGMENT_SHADER,"fsh"));
            glLinkProgram(p);
            if(glGetProgrami(p,GL_LINK_STATUS)==0)throw new IllegalStateException(glGetProgramInfoLog(p));
            System.out.println("GLSL 150 link OK");
            verifyMap(p);
            glfwDestroyWindow(window);
        }finally{glfwTerminate();}
    }
}
