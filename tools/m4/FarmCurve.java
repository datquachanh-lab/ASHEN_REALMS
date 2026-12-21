import com.ashenrealms.rpg.character.XpProgression;
public final class FarmCurve {
    public static void main(String[] args){
        for(int l=1;l<XpProgression.LEVEL_CAP;l++)System.out.println(XpProgression.requiredXp(l));
    }
}
