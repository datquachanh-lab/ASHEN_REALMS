import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;
import java.awt.image.*;
import javax.imageio.ImageIO;

/** Diagnostic renderer for untextured block palettes. Coordinates match Minecraft XYZ. */
public class Vista {
    int X,Y,Z,w,h,d;
    short[] grid;
    int[] colors,shape,rail;
    byte[] lights;
    boolean night;
    double[] eye,forward,right,up;
    int width,height;
    Vista(Path source)throws Exception{
        var lines=Files.readAllLines(source.resolve("palette.json"));
        var states=lines.stream().filter(l->l.contains("\"")).map(l->l.split("\"")[1]).toList();
        colors=new int[states.size()];shape=new int[colors.length];rail=new int[colors.length];
        for(int i=0;i<colors.length;i++){
            var state=states.get(i);
            var b=state.split("\\[")[0];
            colors[i]=switch(b){
                case "amethyst_block","purple_stained_glass"->0x975abf;
                case "blue_terracotta","lapis_block"->0x304698;
                case "coal_block"->0x242329;
                case "granite"->0x9e6758;
                case "polished_andesite","smooth_stone"->0x979799;
                case "polished_deepslate","deepslate_bricks"->0x45434b;
                case "deepslate_tiles","cracked_deepslate_tiles"->0x383840;
                case "polished_blackstone_bricks","polished_blackstone"->0x29242e;
                case "netherrack"->0x743836;
                case "light_blue_concrete","cyan_stained_glass"->0x289ccd;
                case "cyan_concrete"->0x0c7888;
                case "beacon","diamond_block"->0x5adcd6;
                case "magma_block"->0xd45017;
                case "polished_basalt","smooth_basalt"->0x535157;
                case "tuff"->0x63665f;
                case "purple_concrete"->0x673096;
                case "black_concrete"->0x16151c;
                case "raw_copper_block"->0xaa6546;
                case "raw_iron_block"->0xd9b597;
                case "orange_concrete"->0xef7416;
                case "gold_ore"->0xc49945;
                case "iron_ore"->0xa78875;
                case "deepslate_redstone_ore"->0x743a3d;
                case "coal_ore"->0x444143;
                case "rail"->0x826a51;
                case "yellow_stained_glass"->0xffbd58;
                case "pink_terracotta"->0xb25557;
                case "dark_oak_wood"->0x40271e;
                case "spruce_wood"->0x503528;
                case "stripped_spruce_wood"->0x795136;
                case "water"->0x308692;
                case "moss_block"->0x73943f;
                case "grass_block"->0x82a751;
                case "cave_vines_plant","cave_vines"->0x477135;
                case "azalea_leaves","birch_leaves"->0x7fa443;
                case "flowering_azalea_leaves"->0x739457;
                case "cherry_leaves","pink_wool","pink_concrete"->0xe696af;
                case "mangrove_leaves","jungle_leaves","dark_oak_leaves"->0x296044;
                case "cherry_planks","stripped_cherry_log"->0xf1baab;
                case "cherry_log","mangrove_log"->0x482435;
                case "mangrove_planks","stripped_mangrove_log"->0x873f34;
                case "birch_planks","stripped_birch_log"->0xe7cc95;
                case "verdant_froglight","pearlescent_froglight","glowstone"->0xffe397;
                case "prismarine_bricks","prismarine"->0x62bba7;
                case "dark_prismarine"->0x28554e;
                case "bookshelf"->0xa45f30;
                case "lectern"->0x986239;
                case "emerald_block"->0x27bc66;
                case "oak_leaves"->0x517531;
                case "spruce_leaves"->0x32624c;
                case "gravel"->0x998f81;
                case "sand","sandstone","smooth_sandstone"->0xe4ca8b;
                case "stone_bricks","chiseled_stone_bricks"->0x86817b;
                case "stone","andesite"->0x838282;
                case "coarse_dirt","rooted_dirt","dirt"->0x936347;
                case "packed_mud"->0xb08c64;
                case "oak_planks","stripped_oak_log"->0xc6995f;
                case "spruce_log"->0x513726;
                case "stripped_spruce_log","spruce_planks","spruce_stairs","spruce_slab","composter"->0x95663d;
                case "dark_oak_log"->0x35271f;
                case "bricks","brick_slab","terracotta"->0xae5b46;
                case "smooth_quartz","quartz_pillar","snow_block","white_concrete","quartz_block","iron_block","calcite","white_wool","polished_diorite"->0xefe4cf;
                case "iron_bars","chain","cauldron"->0x514e4d;
                case "red_wool"->0xa62635;
                case "bone_block","cut_sandstone"->0xdecfaa;
                case "red_sandstone","orange_terracotta"->0xb45227;
                case "brown_terracotta"->0x633e2b;
                case "red_terracotta"->0x8a3723;
                case "tuff_bricks"->0x606764;
                case "blue_concrete"->0x323a8c;
                case "blue_ice"->0x648fdc;
                case "obsidian"->0x21182c;
                case "red_nether_bricks"->0x5c151e;
                case "red_concrete"->0x9f2422;
                case "nether_bricks"->0x321621;
                case "crying_obsidian"->0x452865;
                case "blue_wool"->0x333b86;
                case "cyan_wool","cyan_wall_banner"->0x118b97;
                case "hay_block","yellow_wool","gold_block","raw_gold_block","yellow_carpet"->0xffc538;
                case "yellow_terracotta","orange_wool","honeycomb_block","orange_stained_glass"->0xd28024;
                case "light_blue_stained_glass","packed_ice","light_blue_carpet"->0x76b9d3;
                case "lantern","shroomlight","end_rod","ochre_froglight","sea_lantern"->0xffe397;
                default->b.contains("dark_oak")?0x533523:b.contains("oxidized")?0x409780:b.contains("weathered")?0x599478:b.contains("copper")?0xd47c50:b.contains("deepslate")||b.contains("blackstone")?0x40414f:0x726d68;
            };
            if(b.equals("rail"))rail[i]=state.contains("east_west")?1:2;
            shape[i]=b.contains("slab")?(state.contains("top")?2:1):b.endsWith("fence")||b.contains("chain")||b.contains("rod")||b.contains("bars")?3:b.contains("lantern")&&!b.contains("sea")?4:(b.contains("carpet")||b.equals("rail"))?5:0;
        }
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(source.resolve("south.bin"))))){
            X=in.readInt();Y=in.readInt();Z=in.readInt();w=in.readInt();h=in.readInt();d=in.readInt();
            grid=new short[w*h*d]; lights=new byte[grid.length];
            for(int i=0;i<grid.length;i++)grid[i]=in.readShort();
        }
        for(int i=0;i<grid.length;i++)if(colors[grid[i]]==0xffe397){
            for(int y=-10;y<=10;y++)for(int x=-10;x<=10;x++)for(int z=-10;z<=10;z++){
                if(i%w+x<0||i%w+x>=w||i/w%d+z<0||i/w%d+z>=d)continue;
                int k=i+(y*d+z)*w+x;
                if(k>=0&&k<grid.length)lights[k]=(byte)Math.max(lights[k],Math.max(0,100-y*y-x*x-z*z));
            }
        }
    }
    static double[] norm(double a,double b,double c){
        double n=Math.sqrt(a*a+b*b+c*c);return new double[]{a/n,b/n,c/n};
    }
    static int ch(double n){return n<0?0:n>255?255:(int)n;}
    static int rgb(double r,double g,double b){return ch(r)*65536+ch(g)*256+ch(b);}
    int ray(double dx,double dy,double dz){
        int x=(int)eye[0],y=(int)eye[1],z=(int)eye[2],sx=dx>0?1:-1,sy=dy>0?1:-1,sz=dz>0?1:-1;
        double ix=1/Math.abs(dx),iy=1/Math.abs(dy),iz=1/Math.abs(dz);
        double ax=(dx>0?x+1-eye[0]:eye[0]-x)*ix,ay=(dy>0?y+1-eye[1]:eye[1]-y)*iy,az=(dz>0?z+1-eye[2]:eye[2]-z)*iz;
        double t=0,shade=1,sky=Math.max(0,Math.min(1,dy*2));
        double sr=night?24:234-135*sky,sg=night?36:222-62*sky,sb=night?66:208+10*sky;
        for(int step=0;step<800;step++){
            if(ax<ay&&ax<az){t=ax;ax+=ix;x+=sx;shade=sx>0?.72:.87;}
            else if(ay<az){t=ay;ay+=iy;y+=sy;shade=sy<0?1.13:.51;}
            else {t=az;az+=iz;z+=sz;shade=sz>0?.97:.62;}
            if(x<0||x>=w||y<0||y>=h||z<0||z>=d)break;
            int k=(y*d+z)*w+x,id=grid[k];
            if(id==0)continue;
            double a=eye[0]+dx*t-x,b=eye[1]+dy*t-y,c=eye[2]+dz*t-z;
            int surface=colors[id];
            if(shape[id]!=0){
                double r=shape[id]==3?.115:shape[id]==4?.29:.5;
                double bot=shape[id]==2?.5:0,top=shape[id]==1?.5:shape[id]==5?.07:shape[id]==4?.75:1;
                double u=Math.max((.5-r*sx-a)/dx,Math.max(((sy>0?bot:top)-b)/dy,(.5-r*sz-c)/dz));
                double v=Math.min((.5+r*sx-a)/dx,Math.min(((sy>0?top:bot)-b)/dy,(.5+r*sz-c)/dz));
                if(u>v)continue;
                if(rail[id]!=0){
                    double q=Math.max(0,u);
                    double lateral=rail[id]==1?c+q*dz:a+q*dx;
                    double along=rail[id]==1?a+q*dx:c+q*dz;
                    if(Math.abs(Math.abs(lateral-.5)-.31)<.065)surface=0xb8b9bb;
                    else if(Math.abs(along-.5)<.16)surface=0x8c5325;
                    else continue;
                }
            }
            int col=surface;
            double light=Math.pow(lights[k]/100.,3)*(night?.94:.32);
            double fog=1-Math.exp(-t*t/(night?13500:32000));
            double noise=1+(((x*797+y*257+z*17+z*x*13)&15)-7)*.008;
            if(col==0x308692)noise+=.06*Math.cos(3*z+x*.75);
            double sun=night?.37:1;
            for(int i=1;i<=22;i++){
                int tx=x-i/2,tz=z-i*2/3,ty=y+i;
                if(tx<0||tz<0||ty>=h)break;
                if(grid[(ty*d+tz)*w+tx]!=0){sun*=.68;break;}
            }
            double s=shade*noise*sun;
            int grain=(int)(16*a)*113+(int)(16*b)*79+(int)(16*c)*241+31*k;
            s*=.966+((grain^(grain>>>3))&15)*.0045;
            if(y<h-1&&x>0&&x<w-1&&z>0&&z<d-1&&shade>1){
                int n=k+w*d;
                for(int j:new int[]{n-1,n+1,n-w,n+w})if(grid[j]!=0)s*=.89;
            }
            if(col==0xffe397)s=1.3;
            return rgb(sr*fog+(1-fog)*((col>>16)*(s*(night?.65:1.05)+light*.98)+light*43),
                sg*fog+(1-fog)*((col>>8&255)*(s+light*.66)+light*16),
                sb*fog+(1-fog)*((col&255)*(s*(night?1.43:.94)+light*.28)+light*5));
        }
        return rgb(sr,sg,sb);
    }
    void render(Path path,String key,double x,double y,double z,double a,double b,double c,double fov)throws Exception{
        eye=new double[]{x-X,y-Y,z-Z};forward=norm(a-x,b-y,c-z);right=norm(-forward[2],0,forward[0]);
        up=new double[]{-right[2]*forward[1],right[2]*forward[0]-right[0]*forward[2],right[0]*forward[1]};
        double scale=Math.tan(Math.toRadians(fov*.5))*2/width;
        var im=new BufferedImage(width,height,BufferedImage.TYPE_INT_RGB);
        IntStream.range(0,height).parallel().forEach(j->{
            double v=(height*.5-j-.5)*scale;
            for(int i=0;i<width;i++){
                double u=(i+.5-width*.5)*scale;
                im.setRGB(i,j,ray(forward[0]+right[0]*u+up[0]*v+1e-10,forward[1]+up[1]*v+1e-10,forward[2]+right[2]*u+up[2]*v+1e-10));
            }
        });
        ImageIO.write(im,"png",path.resolve(key+(night?"-night":"")+".png").toFile());
    }
    public static void main(String[] args)throws Exception{
        var source=Path.of(args[0]);
        var v=new Vista(source);
        v.width=Integer.parseInt(args[1]);v.height=v.width*9/16;
        for(int i=0;i<2;i++){
            v.night=i==1;
            if(args.length==10&&args[2].equals("view")){
                v.render(source,"view",Double.parseDouble(args[3]),Double.parseDouble(args[4]),Double.parseDouble(args[5]),Double.parseDouble(args[6]),Double.parseDouble(args[7]),Double.parseDouble(args[8]),Double.parseDouble(args[9]));
                continue;
            }
            if(args.length>2&&args[2].equals("sylvaris")){
                v.render(source,"grove",.5,71.62,.5,5,79,-53,86);
                v.render(source,"forge",30,71.62,-5,33,77,-32,82);
                v.render(source,"lyra",-30,71.62,-5,-32,79,-36,84);
                v.render(source,"trail",10,71.62,-84,15,75,-121,83);
                v.render(source,"glade",41,71.62,-171,69,80,-228,82);
                v.render(source,"court",0,113,27,0,73,-24,88);
                continue;
            }
            if(args.length>2&&args[2].startsWith("zone")){
                int n=Integer.parseInt(args[2].substring(4))-1;
                int[][] centers={{20,-50,0,-109},{297,36,364,39},{-259,0,-286,-60},{-113,520,-188,536},{-475,-165,-570,-162},{0,-520,-13,-599}};
                int[] c=centers[n];
                v.render(source,"vista",c[0],67.62,c[1],c[2],n==5?99:81,c[3],75);
                v.render(source,"plan",c[0]+39,127,c[1]+63,c[0],66,c[1],103);
                continue;
            }
            if(args.length>2&&args[2].equals("guild")){
                v.render(source,"commission",66,67.62,172.5,57,68,172.5,97);
                v.render(source,"forge",124,67.62,172.5,134,68,172.5,97);
                v.render(source,"vault",68,67.62,195.5,55,68,195.5,97);
                v.render(source,"merchant",122,67.62,195.5,134,68,195.5,97);
                continue;
            }
            if(args.length>2&&args[2].equals("bear")){
                v.render(source,"lodge",-270,77,-333,-280,88,-394,79);
                continue;
            }
            if(args.length>2&&args[2].equals("hook")){
                v.render(source,"axe",344,78,-264,415,96,-280,79);
                continue;
            }
            if(args.length>2&&args[2].equals("ring")){
                v.render(source,"prism",261,80,293,334,97,320,88);
                continue;
            }
            if(args.length>2&&args[2].equals("boss")){
                v.render(source,"sentinel",458,80,492,480,103,569,80);
                v.render(source,"court",540,111,431,480,71,480,90);
                v.render(source,"rally",480,75.62,462,480,75,484,86);
                continue;
            }
            if(args.length>2&&args[2].equals("city")){
                v.render(source,"dawn",139,121,252,88,74,174,94);
                v.render(source,"spawn",95.5,67.62,175.5,80,78,131,92);
                v.render(source,"smith",99,67.62,171,126,72,172,80);
                v.render(source,"south",97,67.62,188,96,73,223,84);
                v.render(source,"guard",96,67.62,101,85,84,139,93);
                continue;
            }
            v.render(source,"crossing",-27.5,67.62,394.5,-58,71,451,77);
            v.render(source,"pier",-165,91,656,-109,74,608,73);
            v.render(source,"quay",-111,67.62,572,-111,71,600,83);
            v.render(source,"arena",-322,71.62,234,-340,72,260,80);
            v.render(source,"harbor",-159,124,490,-65,65,515,94);
            v.render(source,"arc",-390,108,320,-340,70,260,93);
            v.render(source,"tide",-105,90,405,-48,72,436,77);
            v.render(source,"inn",-67,71,508,-39,73,503,84);
        }
    }
}
