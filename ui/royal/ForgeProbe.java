package com.ashenrealms.rpg.gui;

import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import java.util.zip.ZipFile;
import java.util.HashSet;
import javax.imageio.ImageIO;
import com.google.gson.*;
import static java.nio.charset.StandardCharsets.UTF_8;

/** Run next to LayoutProbe against the candidate JAR and the two immutable archives. */
public class ForgeProbe {
    static byte[] read(ZipFile pack,String key) throws IOException {
        try (var stream=pack.getInputStream(java.util.Objects.requireNonNull(pack.getEntry(key),key))) {
            return stream.readAllBytes();
        }
    }
    static JsonObject parse(ZipFile pack,String key) throws IOException {
        return JsonParser.parseString(new String(read(pack,"assets/ashen/"+key+".json"),UTF_8)).getAsJsonObject();
    }
    public static void main(String[] args)throws Exception {
        try(var base=new ZipFile(args[0]); var pack=new ZipFile(args[1])){
            var entries=base.entries();
            while(entries.hasMoreElements()){
                var k=entries.nextElement().getName();
                if(!java.util.Arrays.equals(read(base,k),read(pack,k))) throw new AssertionError(k);
            }
            var probe=new LayoutProbe(pack);
            var background=probe.render(RoyalUi.page(4),156);
            LayoutProbe.verifySlots(background,4);
            var recipes=background.createGraphics();
            var atlas=new BufferedImage(360,360,BufferedImage.TYPE_INT_RGB);
            var g=atlas.createGraphics();
            g.setColor(new Color(0x321c18));g.fillRect(0,0,360,360);
            var fingerprints=new HashSet<String>();
            int i=0;
            for (String row:Files.readAllLines(Path.of(args[2]))){
                String id=row.split(",")[0];
                if(ForgeIcon.model(false,id)!=null)throw new AssertionError("fallback");
                var key=ForgeIcon.model(true,id);
                String model=parse(pack,"items/"+key.getKey()).getAsJsonObject("model").get("model").getAsString();
                String texture=parse(pack,"models/"+model.substring(6)).getAsJsonObject("textures").get("layer0").getAsString();
                if(!key.toString().equals("ashen:smith/"+id)||!model.equals("ashen:item/smith/"+id)||!texture.equals(model))throw new AssertionError(id);
                byte[] art=read(pack,"assets/ashen/textures/"+texture.substring(6)+".png");
                fingerprints.add(java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(art)));
                var icon=ImageIO.read(new ByteArrayInputStream(art));
                if(icon.getWidth()!=64||icon.getHeight()!=64)throw new AssertionError(id);
                int coverage=0;
                for(int y=0;y<64;y++)for(int x=0;x<64;x++)if((icon.getRGB(x,y)>>>24)>127)coverage++;
                if(coverage<250||coverage>3600)throw new AssertionError(id+" "+coverage);
                g.drawImage(icon,i%5*72+4,i/5*72+4,null);
                if(i<18)recipes.drawImage(icon,200+i%7*72,272+i/7*72,null);
                if(i==24)recipes.drawImage(icon,632,200,null);
                i++;
            }
            if(i!=25||fingerprints.size()!=25||pack.size()!=base.size()+75)throw new AssertionError();
            String[] tabs={"forge","upgrade","repair","runes","fusion","elven_focus"};
            for(int j=0;j<6;j++)recipes.drawImage(ImageIO.read(new ByteArrayInputStream(read(pack,
                    "assets/ashen/textures/item/"+tabs[j]+".png"))),128+j*72,200,null);
            g.dispose();recipes.dispose();
            ImageIO.write(atlas,"png",new File("symbols.png"));
            ImageIO.write(background,"png",new File("craft.png"));
            System.out.println("base entries "+base.size()+", unique icons "+fingerprints.size()+", pack "+RoyalUi.FORGE_PACK);
        }
    }
}
