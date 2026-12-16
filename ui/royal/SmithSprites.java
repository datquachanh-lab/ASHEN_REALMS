import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;

/** Export the 25 authored smith menu symbols on transparent, power-of-two canvases. */
class SmithSprites {
    public static void main(String[] args) throws IOException {
        BufferedImage sheet=ImageIO.read(new File("smith.png"));
        Path out=Paths.get(args[0]);
        for (String line:Files.readAllLines(Path.of("smith.csv"))) {
            String[] fields=line.split(",");
            int x=Integer.parseInt(fields[1]),y=Integer.parseInt(fields[2]);
            int w=Integer.parseInt(fields[3]),h=Integer.parseInt(fields[4]);
            BufferedImage tile=new BufferedImage(64,64,BufferedImage.TYPE_INT_ARGB);
            Graphics2D g=tile.createGraphics();
            g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
            g.drawImage(sheet,2,2,62,62,x,y,x+w,y+h,null);
            g.dispose();
            ImageIO.write(tile,"png",out.resolve(fields[0]+".png").toFile());
        }
    }
}
