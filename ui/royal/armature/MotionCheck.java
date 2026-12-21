import static java.lang.Math.*;
import static org.lwjgl.opengl.GL32C.*;
import java.util.*;
import java.nio.file.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;

class MotionCheck extends BodyCheck {
    static Batch pose(Batch src,Map<String,double[]> frame, String mesh,double pitch,double yaw){
        List<Vertex> points=new ArrayList<>();
        for(Vertex v:src.vertices()){
            double[] p=frame.get(mesh+" "+v.part());
            float[] f=v.data().clone();
            for(int k:new int[]{3,8}){
                double x=f[k],y=f[k+1],z=f[k+2];
                double a=y*cos(p[3])-z*sin(p[3]),b=y*sin(p[3])+z*cos(p[3]);
                double c=x*cos(p[4])+b*sin(p[4]),d=-x*sin(p[4])+b*cos(p[4]);
                x=c*cos(p[5])-a*sin(p[5]);
                y=c*sin(p[5])+a*cos(p[5]);
                z=d;
                if(k==3){x+=p[0];y+=p[1]-8;z+=p[2];}
                double ux=x*cos(yaw)-z*sin(yaw),uz=x*sin(yaw)+z*cos(yaw);
                f[k]=(float)ux;
                f[k+1]=(float)(y*cos(pitch)-uz*sin(pitch));
                f[k+2]=(float)(y*sin(pitch)+uz*cos(pitch));
            }
            f[0]=f[2]=0; f[1]=8;
            points.add(new Vertex(v.part(),f));
        }
        return new Batch(points,src.texture());
    }
    static void render(Path dir,List<Batch> batches,String form)throws Exception{
        var frames = new TreeMap<Integer,Map<String,double[]>>();
        for(String line:Files.readAllLines(dir.resolve("poses.tsv"))){
            String[] s=line.split(" ");
            frames.computeIfAbsent(Integer.parseInt(s[0]),i->new HashMap<>()).put(s[1]+" "+s[2],
                Arrays.stream(s,3,9).mapToDouble(Double::parseDouble).toArray());
        }
        if(frames.size()!=24)throw new AssertionError();
        float f=(float)(1/tan(toRadians(35)));
        glUniformMatrix4fv(u("ProjMat"),false,new float[]{f*H/W,0,0,0,0,f,0,0,0,0,-1.002f,-1,0,0,-.2f,0});
        var sheet=new BufferedImage(6*200,4*240,BufferedImage.TYPE_INT_RGB);
        double maxDelta=0;
        for(int i=0;i<24;i++){
            var frame=frames.get(i);
            for(String name:List.of("head","body","left_arm","right_arm","left_leg","right_leg"))
                for(String layer:List.of("inner","outer"))
                    for(int j=0;j<6;j++)maxDelta=max(maxDelta,abs(frame.get(form+" "+name)[j]-frame.get(layer+" "+name)[j]));
            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
            for(int k=0;k<3;k++)draw(pose(batches.get(k),frame,List.of(form,"inner","outer").get(k),.24*sin(i*.42),i*PI/12),0,0);
            int[] pixels=new int[W*H];
            glReadPixels(0,0,W,H,GL_RGBA,GL_UNSIGNED_BYTE,pixels);
            if(glGetError()!=0)throw new AssertionError();
            for(int y=0;y<240;y++)for(int x=0;x<200;x++){
                int px=pixels[(H/2+119-y)*W+x+W/2-100];
                sheet.setRGB(i%6*200+x,i/6*240+y,Integer.reverseBytes(px)>>>8);
            }
        }
        System.out.println(form+" max pivot or rotation delta "+maxDelta);
        ImageIO.write(sheet,"png",dir.resolve("motion-"+form+".png").toFile());
    }
}
