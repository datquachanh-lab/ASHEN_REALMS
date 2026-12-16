import java.io.File;
import javax.imageio.ImageIO;

// Join the existing top plate beneath its action slot. The server keeps all 54 hit boxes.
class PanelArt extends ForgeArt {
    public static void main(String[] args)throws Exception {
        plate=ImageIO.read(new File("panel.png"));
        icons=ImageIO.read(new File("atlas.png"));
        plate("",264);
        banner(112,151,170,"SỔ TAY THỢ RÈN");
        String[] labels={"Chọn bản vẽ","Đối chiếu chi phí","Xác nhận"};
        String[] hints={"Xem yêu cầu lớp","Kiểm tra nguyên liệu","Bấm ô thao tác"};
        for(int i=0;i<3;i++){
            int x=55+57*i;
            box(x-27,169,54,54,0xffe5b6,0x9c6439);
            token(x-10,173,20);
            icon(new int[]{31,35,32}[i],x-9,174,18);
            txt(labels[i],x,204,6,ink,true,49);
            txt(hints[i],x,214,5,ink,true,49);
        }
        txt("Rê chuột lên biểu tượng để xem chi tiết",112,240,6,ink,true,162);
        for(int i=0;i<12;i++)tile("desk"+i,out.getSubimage(i%4*224,(138+i/4*42)*4,224,168));
    }
}
