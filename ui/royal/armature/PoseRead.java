import java.nio.file.*;
import java.util.*;
/** Capture independent player and armor animation transforms without a game session. */
class PoseRead {
    static double ramp(double t,double a,double b){
        double x=Math.clamp((t-a)/(b-a),0.,1.);
        return x*x*(3-2*x);
    }
    public static void main(String[] args) throws Exception {
        ab.a();
        akx.a();
        var models = new LinkedHashMap<String,gcp<gzx>>();
        for (boolean slim : new boolean[]{true,false}) {
            var data=gdh.a(new gfi(0),slim);
            models.put(slim?"slim":"classic",new gdh(gfk.a(data,64,64).a(),slim));
        }
        for (boolean inner : new boolean[]{false,true}) {
            var data=gco.a(new gfi(inner?.5f:1f));
            models.put(inner?"inner":"outer",new gco<>(gfk.a(data,64,32).a()));
        }
        boolean reel=Boolean.getBoolean("reel");
        boolean sweep=Boolean.getBoolean("sweep");
        try(var out=Files.newBufferedWriter(Path.of(reel?"projection":sweep?"split":"integration",reel?"reel.tsv":sweep?"sweep.tsv":"poses.tsv"))){
            double cycle=0;
            for (int i=0;i<(reel?360:sweep?144:24);i++){
                var state = new gzx();
                state.u=30+i;
                state.aa=(float)(40*Math.sin(i*.3));
                state.ab=(float)(20*Math.cos(i*.3));
                state.ad=i*.72f;
                state.ae=i<12?.95f:.28f;
                state.I=state.af=state.ag=1;
                state.N=state.A=i>=18;
                state.e=state.L=bvc.b;
                state.f=gcp.a.b;
                state.H=i<12?0:(i%6)/6f;
                if(sweep){
                    state.ad=(float)((i%24)*Math.PI/12/.6662);
                    state.ae=new float[]{.32f,.80f,1f}[i/48];
                    state.N=state.A=(i/24)%2==1;
                    state.H=(i%6)/6f;
                }
                if(reel){
                    double t=i/30.;
                    double walk=ramp(t,1.5,2.2)-ramp(t,6.5,7.3);
                    double run=ramp(t,3.5,4.25)-ramp(t,6.3,7.2);
                    double lean=ramp(t,9.25,9.65)-ramp(t,10.55,11.);
                    cycle+=(walk*1.15+run*.95)*2*Math.PI/30;
                    state.ad=(float)(cycle/.6662);
                    state.ae=(float)(walk*.48+run*.46);
                    state.aa=(float)(Math.sin(t*Math.PI/3)*28);
                    state.ab=(float)(7*Math.sin(t*Math.PI/2)+lean*15);
                    state.u=(float)(t*20);
                    state.N=state.A=lean>.5;
                    state.H=0;
                    for(double stamp:new double[]{7.6,8.45,9.9})
                        if(t>=stamp && t<stamp+.6)state.H=(float)((t-stamp)/.6);
                }
                for(var e:models.entrySet()){
                    var m=e.getValue();
                    m.a(state);
                    int j=0;
                    for(var part:List.of(m.o,m.q,m.r,m.s,m.t,m.u)){
                        String name=List.of("head","body","right_arm","left_arm","right_leg","left_leg").get(j++);
                        out.write(i+" "+e.getKey()+" "+name+" "+part.b+" "+part.c+" "+part.d+" "+part.e+" "+part.f+" "+part.g+"\n");
                    }
                }
            }
        }
    }
}
