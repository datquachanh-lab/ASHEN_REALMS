import java.io.File;
import javax.imageio.ImageIO;

// Join the existing top plate beneath its action slot. The server keeps all 54 hit boxes.
class PanelArt extends ForgeArt {
    public static void main(String[] args)throws Exception {
        plate=ImageIO.read(new File("panel.png"));
        icons=ImageIO.read(new File("atlas.png"));
        // Keep the first 24 units empty so even 240-high GUI space fits.
        // Reuse Journal slots, labels and tab frames at their original coordinates.
        canvas(224,52);
        for(int i=0;i<4;i++)g.drawImage(ImageIO.read(new File("bg4_"+i+".png")),56*i,0,56,52,null);
        var original=out;
        g.dispose();
        canvas(224,52);
        g.drawImage(plate,0,24,224,40,0,0,plate.getWidth(),171,null);
        g.drawImage(original,0,40,224,52,0,160,896,208,null);
        txt("LÒ RÈN ASHEN",112,33.5,6.5,ink,true,116);
        for(int i=0;i<4;i++)tile("bg4_"+i,out.getSubimage(i*224,0,224,208));
        g.dispose();

        // At a logical width of 320 the player's slots project into the middle
        // 126 units. Seal the antialiased texture behind that region only.
        for(int i=0;i<12;i++){
            var tile=ImageIO.read(new File("bg5_"+i+".png"));
            var pen=tile.createGraphics();
            pen.setComposite(java.awt.AlphaComposite.DstOver);
            pen.setColor(new java.awt.Color(0xf6d9ae));
            pen.fillRect(47*4-i%4*224,4*4-i/4*208,130*4,148*4);
            pen.dispose();
            save("bg5_"+i,tile);
        }
        plate("",262);
        banner(112,151,170,"SỔ TAY THỢ RÈN");
        String[] labels={"Chọn thẻ","Xem chi tiết","Thao tác"};
        String[] hints={"Hàng trên cùng","Rê vào biểu tượng","Đọc kỹ trước khi bấm"};
        for(int i=0;i<3;i++){
            int x=55+57*i;
            box(x-27,169,54,54,0xffe5b6,0x9c6439);
            token(x-10,173,20);
            icon(new int[]{31,35,32}[i],x-9,174,18);
            txt(labels[i],x,204,6,ink,true,49);
            txt(hints[i],x,214,5,ink,true,49);
        }
        txt("Hãy trang bị món đồ trước khi nâng, sửa hoặc khảm.",112,240,6,ink,true,162);
        // Fill any antialiasing pinholes inside the vanilla container only.
        g.setComposite(java.awt.AlphaComposite.DstOver);
        g.setColor(new java.awt.Color(0xf6d9ae));
        g.fillRect(23,138,178,116);
        g.dispose();
        var padded=img(896,264*4);
        var copy=padded.createGraphics();
        copy.drawImage(out,0,0,null);
        copy.dispose();
        out=padded;
        for(int i=0;i<12;i++)tile("desk"+i,out.getSubimage(i%4*224,(138+i/4*42)*4,224,168));
    }
}
