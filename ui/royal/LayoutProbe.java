package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.resources.*;
import com.google.gson.*;
import net.kyori.adventure.text.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.util.*;
import java.util.zip.ZipFile;
import java.nio.file.*;
import java.io.*;
import static java.nio.charset.StandardCharsets.UTF_8;

/** Headless, pack-driven layout probe. Does not emulate client sorting or shaders. */
public class LayoutProbe {
    record Glyph(BufferedImage tile,int offset,float advance) {}
    final Map<Character,Glyph> glyphs=new HashMap<>();
    void add(char c,Glyph g) {
        if(glyphs.put(c,g)!=null) throw new AssertionError("duplicate "+(int)c);
    }
    LayoutProbe(ZipFile pack) throws Exception {
        var font=pack.getEntry("assets/ashen/font/royal.json");
        var json=JsonParser.parseString(new String(pack.getInputStream(font).readAllBytes(),UTF_8)).getAsJsonObject();
        for(var val:json.getAsJsonArray("providers")){
            var def=val.getAsJsonObject();
            if(def.has("advances")){
                for(var pair:def.getAsJsonObject("advances").entrySet())
                    add(pair.getKey().charAt(0),new Glyph(null,0,pair.getValue().getAsFloat()));
                continue;
            }
            String file=def.get("file").getAsString().replace("ashen:","assets/ashen/textures/");
            BufferedImage bitmap=ImageIO.read(pack.getInputStream(pack.getEntry(file)));
            int ascent=def.get("ascent").getAsInt(),height=def.get("height").getAsInt();
            JsonArray rows=def.getAsJsonArray("chars");
            int h=bitmap.getHeight()/rows.size();
            if(ascent>height || h!=height*4 || h>256)throw new AssertionError(file);
            for(int row=0;row<rows.size();row++){
                String chars=rows.get(row).getAsString();
                int w=bitmap.getWidth()/chars.length();
                if(w>256 || w*chars.length()!=bitmap.getWidth())throw new AssertionError(file);
                for(int col=0;col<chars.length();col++){
                    var tile=bitmap.getSubimage(col*w,row*h,w,h);
                    int filled=0;
                    scan:for(int x=w-1;x>=0;x--)for(int y=0;y<h;y++)if((tile.getRGB(x,y)>>>24)>0){
                        filled=x+1;break scan;
                    }
                    int advance=Math.round(filled/4f)+1;
                    if(advance!=w/4+1)throw new AssertionError("trimmed "+file+" "+col+" "+row);
                    add(chars.charAt(col),new Glyph(tile,45-ascent,advance));
                }
            }
        }
    }
    BufferedImage render(Component title,int height){
        if(!"ashen:royal".equals(title.font().asString()))throw new AssertionError();
        var result=new BufferedImage(896,height*4,BufferedImage.TYPE_INT_ARGB);
        var g=result.createGraphics();
        float x=32;
        for(char ch:((TextComponent)title).content().toCharArray()){
            Glyph f=Objects.requireNonNull(glyphs.get(ch),"undefined "+(int)ch);
            if(f.tile!=null){
                if(x<0 || f.offset<0 || x*4+f.tile.getWidth()>896 || f.offset*4+f.tile.getHeight()>height*4)
                    throw new AssertionError("clipped "+(int)ch);
                if (x*4 != Math.round(x*4)) throw new AssertionError("fractional atlas pixel");
                g.drawImage(f.tile,Math.round(x*4),f.offset*4,null);
            }
            x+=f.advance;
        }
        g.dispose();
        return result;
    }
    static void verifySlots(BufferedImage img,int page,boolean journal) {
        for(int slot=0;slot<(page<3?27:54);slot++){
            boolean clickable=switch(page){
                case 0 -> slot>=10&&slot<=16;
                case 1 -> slot==11||slot==15;
                case 2 -> slot>=10&&slot<=16&&slot%2==0;
                case 3 -> slot==(journal?4:13)||slot>=19&&slot<=25||slot==39||slot==41;
                case 4 -> slot<=5||slot==7||slot==40||slot>=10&&slot<=34&&slot%9>=1&&slot%9<=7;
                default -> false;
            };
            if(!clickable) continue;
            for(int i=0;i<64;i++)for(int j=0;j<64;j++){
                int px=img.getRGB((32+slot%9*18)*4+i,(50+slot/9*18)*4+j);
                if((px>>>24)>1)throw new AssertionError("overlay "+page+" slot "+slot);
            }
        }
    }
    // The Java client places a large chest at ((width-176)/2, (height-222)/2).
    // Title artwork starts 24 units left and 32 above it. Test every visible subpixel
    // against that origin, independently of the shader's depth ordering.
    static void verifyPanel(BufferedImage forge, BufferedImage profile) {
        verifySlots(forge,4,true);
        int top=forge.getHeight(),bottom=-1,minAlpha=255;
        for(int y=0;y<forge.getHeight();y++) for(int x=0;x<forge.getWidth();x++) {
            int alpha=forge.getRGB(x,y)>>>24;
            if(alpha>=26) { top=Math.min(y,top);bottom=Math.max(y,bottom); }
            if(x>=24*4 && x<200*4 && y>=139*4 && y<254*4)
                minAlpha=Math.min(minAlpha,alpha);
        }
        System.out.println("forge min alpha "+minAlpha+" y "+top/4.+".."+bottom/4.);
        if(minAlpha<255)throw new AssertionError("inventory gap");
        int count=0;
        for(int w:new int[]{320,321,427,480,640,853,960,1280,1920})
            for(int h:new int[]{240,241,255,270,284,285,286,287,300,359,360,480,540,720,1080}) {
                int origin=(h-222)/2-32;
                if(origin*4+top<0 || origin*4+bottom>=4*h)
                    throw new AssertionError("forge clipped at "+w+"x"+h+" y="+
                            (origin+top/4.)+".."+(origin+bottom/4.));
                double sx=Math.min(1.54,(w-2.)/224),sy=Math.min(1.54,(h-2.)/156);
                double dx=w*.5+((w-176)/2-24-w*.5)*sx;
                double dy=h*.5+(origin+65-h*.5)*sy;
                if(dx<0 || dy<0 || dx+224*sx>w || dy+156*sy>h)
                    throw new AssertionError("profile clipped "+w+"x"+h);
                // Test inside the full 176x222 grey background on an empty profile.
                for(int i=0;i<176;i++) for(int j=0;j<222;j++){
                    int px=(int)(4*((w-176)/2+i+.5-dx)/sx);
                    int py=(int)(4*((h-222)/2+j+.5-dy)/sy);
                    if((profile.getRGB(px,py)>>>24)<255)throw new AssertionError("profile gap "+px+","+py);
                }
                count++;
            }
        System.out.println(count+" viewport pairs, visible forge y "+top/4.+".."+bottom/4.);
    }

    public static void main(String[] args)throws Exception {
        LayoutProbe probe;
        try(var archive=new ZipFile(args[0])) {probe=new LayoutProbe(archive);}
        Path out=Files.createDirectories(Path.of(args[1]));
        for(int i=0;i<5;i++){
            var mask=probe.render(RoyalUi.page(i),i<3?102:156);
            verifySlots(mask,i,args.length>2 && args[2].equals("journal"));
            ImageIO.write(mask,"png",out.resolve("page"+i+".png").toFile());
        }
        if(args.length>3 && args[3].equals("panel")) {
            var forge=probe.render(RoyalUi.forgeTitle(true),264);
            ImageIO.write(forge,"png",out.resolve("desk.png").toFile());
            verifyPanel(forge,probe.render(RoyalUi.page(5),156));
        }
        boolean compact=probe.glyphs.containsKey((char)0xe390);
        int longer=0;
        var sheet=new BufferedImage(7*176,520,BufferedImage.TYPE_INT_RGB);
        var g=sheet.createGraphics();
        UUID uuid=new UUID(9,7);
        var stats=CharacterStats.calculate(uuid,BaseStats.defaults(),List.of(),List.of(),null);
        var pool=new ResourceSnapshot(uuid,Map.of(ResourceType.HP,380.,ResourceType.MP,70.,
                ResourceType.STA,35.,ResourceType.POISE,12.),Map.of(ResourceType.HP,390.,ResourceType.MP,90.,
                ResourceType.STA,100.,ResourceType.POISE,50.));
        int n=0;
        BufferedImage base=null;
        BufferedImage[] roles=new BufferedImage[5];
        for(Race race:Race.values())for(CharacterGender gender:CharacterGender.values()){
            var d=CharacterData.createNew(uuid,"Aren_Tower",race,1,0L).withIdentity(1L,gender);
            d.setGold(150); d.setXp(890); d.setLevel(12);
            for(int i=0;i<=4;i++){
                d.setPlayerClass(i==4?null:PlayerClass.values()[i]);
                d.setTutorialCompleted(true);
                var img=probe.render(RoyalUi.profile(d,stats,pool),156);
                if (compact) {
                    for (String name:List.of("LongUsername123","Aren_LongName123","WWWWWWWWWWWWWWWW")) {
                        d.setUsername(name);
                        var extended=probe.render(RoyalUi.profile(d,stats,pool,true),156);
                        for (int y=0;y<624;y++) for (int x=0;x<896;x++) {
                            if (x>=340 && x<564 && y>=88 && y<116) continue;
                            if (extended.getRGB(x,y)!=img.getRGB(x,y)) throw new AssertionError("name overflow "+n);
                        }
                        if (n==0) ImageIO.write(extended,"png",out.resolve(name+".png").toFile());
                        longer++;
                    }
                    d.setUsername("Aren_Tower");
                }
                if(n==0)base=img;
                if(n<5){
                    roles[i]=img.getSubimage(352,172,248,36);
                    ImageIO.write(roles[i],"png",out.resolve("role"+i+".png").toFile());
                }
                if(i==0)ImageIO.write(img.getSubimage(420,132,144,28),"png",out.resolve("race"+race.ordinal()+".png").toFile());
                var composite=new BufferedImage(896,624,BufferedImage.TYPE_INT_ARGB);
                var pen=composite.createGraphics();
                pen.setComposite(java.awt.AlphaComposite.Src);
                pen.drawImage(base,0,0,null);
                pen.drawImage(roles[i],352,172,null);
                pen.drawImage(ImageIO.read(out.resolve("race"+race.ordinal()+".png").toFile()),420,132,null);
                int portrait=2*race.ordinal()+gender.ordinal();
                if(i==0)ImageIO.write(img.getSubimage(52,104,176,260),"png",out.resolve("look"+portrait+".png").toFile());
                pen.drawImage(ImageIO.read(out.resolve("look"+portrait+".png").toFile()),52,104,null);
                pen.dispose();
                for(int y=0;y<624;y++)for(int x=0;x<896;x++)
                    if(composite.getRGB(x,y)!=img.getRGB(x,y))throw new AssertionError("layout mismatch "+n+" "+x+" "+y);
                if(n==0||n==9)ImageIO.write(img,"png",out.resolve("profile"+n+".png").toFile());
                if(i==0)g.drawImage(img.getSubimage(52,104,176,260),race.ordinal()*176,gender.ordinal()*260,null);
                n++;
            }
            d.setUsername("LongUsername1234");
            if(RoyalUi.profile(d,stats,pool)!=null)throw new AssertionError("overflow fallback");
        }
        g.dispose(); ImageIO.write(sheet,"png",out.resolve("portraits.png").toFile());
        if (compact && longer!=210) throw new AssertionError(longer);
        System.out.println(longer+" compact layouts");
        System.out.println(probe.glyphs.size()+" glyphs, "+n+" profiles, 5 menu masks, 14 long names");
    }
}
