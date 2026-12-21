import java.util.*;
import java.io.*;
import java.lang.reflect.*;
import org.joml.Vector3f;

/** Read baked model vertices offline. Yarn 1.21.4+build.8 official names. */
public class NativeArm {
    static Object field(Object o,String k) throws Exception {
        Field f=o.getClass().getDeclaredField(k);
        f.setAccessible(true);
        return f.get(o);
    }
    public static void main(String[] args)throws Exception{
        Class<?> dilation=Class.forName("gfi"), data=Class.forName("gfm"), texture=Class.forName("gfk");
        for(String mode:List.of("outer","inner","slim","classic")){
        boolean skin=mode.equals("slim")||mode.equals("classic");
        Object inflate=dilation.getConstructor(float.class).newInstance(skin?0f:mode.equals("outer")?1f:.5f);
        Object layer=skin?Class.forName("gdh").getMethod("a",dilation,boolean.class).invoke(null,inflate,mode.equals("slim")):
            Class.forName("gco").getMethod("a",dilation).invoke(null,inflate);
        Object root=texture.getMethod("a").invoke(texture.getMethod("a",data,int.class,int.class).invoke(null,layer,64,skin?64:32));
        try(var out=new PrintWriter(mode+".tsv")){
            for(String name:List.of("right_arm","left_arm","body","head","right_leg","left_leg")){
                Object part=root.getClass().getMethod("b",String.class).invoke(root,name);
                emit(out,name,part,part);
                if(skin)for(Object child:((Map<?,?>)field(part,"n")).values())emit(out,name,part,child);
            }
        }
        }
    }
    static void emit(PrintWriter out,String name,Object pivot,Object part)throws Exception{
        for(Object cube:(List<?>)field(part,"m")){
            for(Object face:(Object[])field(cube,"a")){
                Vector3f normal=(Vector3f)field(face,"b");
                for(Object v:(Object[])field(face,"a")){
                    Vector3f pos=(Vector3f)field(v,"a");
                    out.printf(Locale.ROOT,"%s %f %f %f %f %f %f %f %f %f %f %f%n",name,field(pivot,"b"),field(pivot,"c"),field(pivot,"d"),pos.x,pos.y,pos.z,field(v,"b"),field(v,"c"),normal.x,normal.y,normal.z);
                }
            }
        }
    }
}
