import static org.lwjgl.glfw.GLFW.*;
import static org.lwjgl.opengl.GL32C.*;
import org.lwjgl.opengl.GL;
import java.nio.file.*;
import java.nio.ByteBuffer;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

class ArmCheck {
    static final int N=320;
    static int p;
    static byte[] volume;
    static double worst;
    static int order;
    static int expectedPixels=-1;
    static int u(String name){return glGetUniformLocation(p,name);}
    static void bind(String name,int size,float[] value){
        int a=glGetAttribLocation(p,name);
        if(a<0)return;
        glBindBuffer(GL_ARRAY_BUFFER,glGenBuffers());
        glBufferData(GL_ARRAY_BUFFER,value,GL_STATIC_DRAW);
        glEnableVertexAttribArray(a);
        glVertexAttribPointer(a,size,GL_FLOAT,false,0,0);
    }
    // Project all occupied cell corners independently of GLSL UV derivatives.
    static void checkBounds(double yaw,double pitch,boolean mirror,int[] measured){
        double x0=N,y0=N,x1=0,y1=0;
        for(int index=0;index<64*128*64;index++){
            if(volume[4*((32+index/1024)*2304+1216+index%1024)+3]==0)continue;
            for(int k=0;k<8;k++){
                double x=((index%64+(k&1))/8.-4)*(mirror?-1:1);
                double y=((index/64%128+((k>>1)&1))/8.-8);
                double z=((index/8192+(k>>2))/8.-4);
                double vz=y*sin(pitch)+z*cos(pitch);
                double distance=48+x*sin(yaw)-vz*cos(yaw);
                double sx=N*.5*(1+5*(x*cos(yaw)+vz*sin(yaw))/distance);
                double sy=N*.5*(1+5*(y*cos(pitch)-z*sin(pitch))/distance);
                x0=min(x0,sx);y0=min(y0,sy);x1=max(x1,sx);y1=max(y1,sy);
            }
        }
        double[] expected={x0,y0,x1,y1};
        for(int i=0;i<4;i++){
            double delta=abs(expected[i]-measured[i]);
            worst=max(worst,delta);
            if(delta>2) throw new AssertionError("screen bound "+i+" delta="+delta);
        }
    }
    static void render(double yaw,double pitch,boolean mirror,BufferedImage image,int dx,int dy,boolean marked){
        float a=(float)cos(yaw),b=(float)sin(yaw),c=(float)cos(pitch),s=(float)sin(pitch);
        float[] pos=new float[12];
        for(int i=0;i<4;i++){
            float x=(i==1||i==2?3:-3)*(mirror?-1:1),y=i>=2?7:-7,z=3;
            pos[i*3]=(a*x+b*(s*y+c*z))/16;
            pos[i*3+1]=(c*y-s*z)/16;
            pos[i*3+2]=(-b*x+a*(s*y+c*z))/16-3;
        }
        float[] source={44/64f,1,48/64f,1,48/64f,20/32f,44/64f,20/32f};
        if(marked){
            float[] xyz=pos.clone(),uv=new float[8];
            for(int i=0;i<4;i++){
                int k=(order+(order>=4?-i:i))&3;
                System.arraycopy(xyz,k*3,pos,i*3,3);
                System.arraycopy(source,k*2,uv,i*2,2);
            }
            bind("UV0",2,uv);
        }
        bind("Position",3,pos);
        glVertexAttrib3f(glGetAttribLocation(p,"Normal"),b*c,-s,a*c);
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
        glDrawElements(GL_TRIANGLES,6,GL_UNSIGNED_INT,0L);
        float[] pixels=new float[N*N*4];
        glReadPixels(0,0,N,N,GL_RGBA,GL_FLOAT,pixels);
        if(glGetError()!=0)throw new AssertionError("GL");
        int[] box={N,N,0,0};int visible=0;double sx=0,sy=0;
        for(int j=0;j<N*N;j++){
            int rgb=0x1E2531;
            if(pixels[4*j+3]>.5f){
                box[0]=min(box[0],j%N);box[1]=min(box[1],j/N);box[2]=max(box[2],j%N+1);box[3]=max(box[3],j/N+1);visible++;sx+=j%N;sy+=j/N;
                rgb=(round(pixels[4*j]*255)<<16)|(round(pixels[4*j+1]*255)<<8)|round(pixels[4*j+2]*255);
            }
            image.setRGB(dx+j%N,dy+N-1-j/N,rgb);
        }
        System.out.printf("yaw %.2f swing %.2f mirrored %b pixels %d center %.1f %.1f%n",yaw,pitch,mirror,visible,sx/max(1,visible),sy/max(1,visible));
        if(!marked && visible!=expectedPixels)throw new AssertionError("control pixels "+visible+" expected "+expectedPixels);
        if(marked)checkBounds(yaw,pitch,mirror,box);
        if(marked && visible<1200)throw new AssertionError("Missing geometry");
    }
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]);
        if(!glfwInit())throw new IllegalStateException();
        glfwWindowHint(GLFW_VISIBLE,GLFW_FALSE);
        glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR,3);
        glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR,2);
        glfwWindowHint(GLFW_OPENGL_PROFILE,GLFW_OPENGL_CORE_PROFILE);
        long w=glfwCreateWindow(N,N,"Offline UV basis",0,0);
        try{
            glfwMakeContextCurrent(w);GL.createCapabilities();glBindVertexArray(glGenVertexArrays());
            glEnable(GL_DEPTH_TEST);glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,glGenBuffers());glBufferData(GL_ELEMENT_ARRAY_BUFFER,new int[]{0,1,2,2,3,0},GL_STATIC_DRAW);
            p=glCreateProgram();
            for(String ext:new String[]{"vsh","fsh"}){
                int id=glCreateShader(ext.equals("vsh")?GL_VERTEX_SHADER:GL_FRAGMENT_SHADER);
                glShaderSource(id,Files.readString(dir.resolve("test."+ext)));
                glCompileShader(id);
                if(glGetShaderi(id,GL_COMPILE_STATUS)==0)throw new AssertionError(glGetShaderInfoLog(id));
                glAttachShader(p,id);
            }
            glLinkProgram(p);
            if(glGetProgrami(p,GL_LINK_STATUS)==0)throw new AssertionError(glGetProgramInfoLog(p));
            glUseProgram(p);
            glUniformMatrix4fv(u("ModelViewMat"),false,new float[]{1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1});
            glUniformMatrix4fv(u("ProjMat"),false,new float[]{5,0,0,0,0,5,0,0,0,0,-1.002f,-1,0,0,-.2f,0});
            glUniform1f(u("FogStart"),40);glUniform1f(u("FogEnd"),50);
            glUniform4f(u("ColorModulator"),1,1,1,1);
            glUniform1i(u("Sampler0"),0);glUniform1i(u("Sampler2"),2);
            glUniform3f(u("Light0_Direction"),0,0,1);glUniform3f(u("Light1_Direction"),0,0,1);
            glVertexAttrib4f(glGetAttribLocation(p,"Color"),1,1,1,1);
            glVertexAttribI2i(glGetAttribLocation(p,"UV2"),0,0);
            glActiveTexture(GL_TEXTURE2);glBindTexture(GL_TEXTURE_2D,glGenTextures());
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,new int[]{-1});
            glActiveTexture(GL_TEXTURE0);glBindTexture(GL_TEXTURE_2D,glGenTextures());
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
            if(args.length>1){Class.forName(Boolean.getBoolean("houses")?"HouseView":Boolean.getBoolean("reel")?"Reel":Boolean.getBoolean("depth")?"DepthCheck":Boolean.getBoolean("guard")?"GuardCheck":"BodyCheck").getDeclaredMethod("check",Path.class).invoke(null,dir);return;}
            byte[] file=Files.readAllBytes(dir.resolve("packed.rgba"));
            volume=file;ByteBuffer buf=ByteBuffer.allocateDirect(file.length);buf.put(file).flip();
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,2304,1152,0,GL_RGBA,GL_UNSIGNED_BYTE,buf);
            bind("UV0",2,new float[]{44/64f,1,48/64f,1,48/64f,20/32f,44/64f,20/32f});
            BufferedImage im=new BufferedImage(N*3,N*2,BufferedImage.TYPE_INT_RGB);
            for(int i=0;i<6;i++)render(new double[]{0,.65,1.57,3.14,-.65,0}[i],new double[]{0,.62,.78,0,-.62,0}[i],i>=4,im,i%3*N,i/3*N,true);
            for(order=0;order<8;order++)for(int i=0;i<24;i++){
                double a=2*PI*i/24;
                render(a,1.3*sin(a*2),i%2==1,new BufferedImage(N,N,BufferedImage.TYPE_INT_RGB),0,0,true);
            }
            System.out.println("Worst projected edge delta in pixels "+worst);
            BufferedImage control=new BufferedImage(N,N,BufferedImage.TYPE_INT_RGB);
            expectedPixels=0;
            bind("UV0",2,new float[]{40/64f,1,44/64f,1,44/64f,20/32f,40/64f,20/32f});
            render(0,0,false,control,0,0,false);
            // Native equipment unrelated to this experiment must render at the exact projected size.
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,1,0,GL_RGBA,GL_UNSIGNED_BYTE,new int[]{-1});
            expectedPixels=2*(int)round(800.*3/45)*2*(int)round(800.*7/45);
            render(0,0,false,control,0,0,false);
            // Deliberately supply the same dimensions without the marker.
            for(int j=0;j<file.length;j++)buf.put(j,(byte)255);
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,2304,1152,0,GL_RGBA,GL_UNSIGNED_BYTE,buf);
            render(0,0,false,control,0,0,false);
            // Orthographic inventory with the marker must retain the original armor face.
            glUniformMatrix4fv(u("ProjMat"),false,new float[]{1,0,0,0,0,1,0,0,0,0,.1f,0,0,0,0,1});
            buf.put(2303*4,(byte)147).put(2303*4+1,(byte)53).put(2303*4+2,(byte)219);
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,2304,1152,0,GL_RGBA,GL_UNSIGNED_BYTE,buf);
            expectedPixels=60*140;
            render(0,0,false,control,0,0,false);
            ImageIO.write(im,"png",dir.resolve("poses.png").toFile());
        } finally{glfwDestroyWindow(w);glfwTerminate();}
    }
}



