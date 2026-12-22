package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.SkillArt;
import org.bukkit.Color;
import org.bukkit.Particle;
import org.bukkit.entity.Player;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

/** Shared cast silhouettes with private dust and confirmed contact glints. */
final class CastCue {
    private final SpellDisplays displays;
    private final PaperSkills skills;
    CastCue(org.bukkit.plugin.Plugin plugin,PaperSkills skills) {
        displays=new SpellDisplays(plugin);
        this.skills=skills;
    }
    private static boolean warned;
    record Point(double side, double up, double forward) {}

    static Point point(SkillArt.Shape shape, int i) {
        double t = i / 11.0, a = Math.PI * i / 6, x = Math.cos(a), y = Math.sin(a);
        return switch (shape) {
            case ARC -> new Point(1.4*t-.7, 1.05+.42*t, 1.1+.5*Math.sin(t*Math.PI));
            case RING -> new Point(.85*x, .18, .85*y);
            case RAY -> new Point(.15, 1.16+.25*t, .9+1.45*t);
            case STAR -> {
                double r = i%3 == 0 ? .48 : .18;
                yield new Point(x*r, 1+y*r, 1.45);
            }
            case GUARD -> new Point(.53*x, 1+.56*y, 1.15+.15*y);
            case VOLLEY -> new Point((i%3-1)*(.1+.28*t), 1+.3*t, 1+i/3*.35);
            case SPIRE -> new Point(.68*x, .2+1.42*t, .68*y);
            case WAVE -> new Point(.85*x, .56+.2*y, 1.35+.35*y);
        };
    }

    // A cast describes intent. Only an observed positive hit may add the impact glint.
    private final java.util.Map<java.util.UUID, Pulse> active = new java.util.HashMap<>();
    private record Pulse(Life life, String id, int start, int length,
                         double x, double y, double z, double yaw) {}

    static Point frame(String id, int i, double t) {
        double u=i/11., a=i*Math.PI/6, x=Math.cos(a), y=Math.sin(a);
        double r=.25+.8*t, s=Math.sin(a+4*t), c=Math.cos(a+4*t);
        double blade=.68*Math.sin(u*Math.PI), fan=(i%3-1)*(.1+.6*t);
        return switch (id) {
            case "basic_vanguard" -> new Point(u*1.6-.8, .78+.62*u, .8+blade+.25*t);
            case "heavy_strike" -> new Point((u-.5)*.65, 1.95-u*1.65, .7+blade+.8*t);
            case "shield_bash" -> new Point(.55*x,1+.58*y,.85+.86*t);
            case "counter_stance" -> new Point(.51*c,1+.55*s,1.2+.16*Math.cos(a*2));
            case "iron_wall" -> new Point((i%4-1.5)*.45,.12+i/4*.38+t*.6,1.25+.2*Math.abs(x));
            case "unbreakable" -> new Point(.78*x,.15+t*(i%3==0?1.9:1.25),.78*y);
            case "basic_arcanist" -> new Point(.15*c,1.14+.15*s,.7+u+t);
            case "arcane_bolt" -> new Point(.21*Math.cos(2*a-6*t),1.18+.21*Math.sin(2*a-6*t),.9+u*1.3+t);
            case "flame_burst" -> new Point(x*r,.23+u+t*.8,1.55+.5*y);
            case "frost_nova" -> new Point(r*x*1.5,.12+(i%2)*t*.35,r*y*1.5);
            case "arcane_shield" -> new Point(c*(i%2==0?.67:.39),1+s*(i%2==0?.67:.39),1.3);
            case "meteor_fall" -> new Point(.45*c,2.55-1.75*t+.4*y,1.8+.4*s);
            case "basic_ranger" -> new Point(.1,1.25+.16*u,.9+u*1.6+t);
            case "precise_shot" -> new Point((1-t)*x*.44,1.36+(1-t)*y*.44,1.2+t*1.1);
            case "rapid_volley" -> new Point(fan,.98+.44*u,1+i/3*.35+t);
            case "hunter_trap" -> new Point(x*.67,.1+(1-t)*.45*(i%2),1.5+.67*y);
            case "shadow_step" -> new Point(.55*x,1.6-u*1.4,.3-t*1.8+u);
            case "rain_of_arrows" -> new Point((i%4-1.5)*.5,2.45-2*t+i/4*.23,1.6+i/4*.5);
            case "basic_warden" -> new Point(.08*x,.97+.45*u,.9+u+t);
            case "healing_light" -> new Point(i%2==0?0:x*.46,1+(i%2==0?y*.6:0)+t*.4,1.3);
            case "sacred_shield" -> new Point(.53*x*(1+y*.4),1+y*.65,1.2+.12*t);
            case "purifying_wave" -> new Point(1.15*x,.54+.33*s,1+t*1.5+.3*y);
            case "guardian_bond" -> new Point(.85*s,1+.28*s*c,1.4+.35*c);
            case "divine_sanctuary" -> new Point(r*c,.14+t*(i%2==0?1.5:.4),r*s);
            case "human_resolve" -> new Point(x*r,1+y*r,1.3);
            case "elven_focus" -> new Point(.28*s,.8+.76*u,.85+t+.23*c);
            case "mountain_stance" -> new Point(x*.76,.1+.65*t*Math.abs(x),.68*y);
            case "dragon_roar" -> new Point(x*r,1+r*y,.95+1.45*t);
            case "predator_instinct" -> new Point((u-.5)+.2*(i%3),1.75-u,1+.3*t);
            case "veil_of_shadow" -> new Point(.75*c,.12+1.65*u,.75*s);
            case "celestial_blessing" -> new Point((i%2==0?-1:1)*(.25+u*.86),.65+u*.8+t*.42,.65+.3*x);
            default -> point(SkillArt.of(id).shape(),i);
        };
    }

    void start(Player p, Cast cast, int tick) {
        String id=cast.skill().id();
        if (SkillArt.of(id)==null) return;
        try {
            var at=p.getLocation();
            Pulse pulse=new Pulse(cast.life(),id,tick,id.startsWith("basic_")?4:10,
                    at.getX(),at.getY(),at.getZ(),Math.toRadians(at.getYaw()));
            active.put(p.getUniqueId(),pulse);
            displays.end(p.getUniqueId());
            draw(p,pulse,0);
            try { displays.begin(p,at,id,pulse.yaw,skills); }
            catch(RuntimeException e) { displays.end(p.getUniqueId()); warn(e); }
        } catch (RuntimeException e) { warn(e); }
    }

    void tick(int now, java.util.function.Function<Life,Player> online) {
        active.values().removeIf(pulse -> {
            int age=now-pulse.start;
            if (age==0) return false;
            var key=pulse.life.id();
            if (age>pulse.length || age<0) { displays.end(key); return true; }
            try {
                Player p=online.apply(pulse.life);
                if (p==null) { displays.end(key); return true; }
                displays.restrict(p,skills);
                if (age%2==0) draw(p,pulse,age);
                else displays.advance(key,pulse.id,pulse.yaw,age,pulse.length);
            } catch (RuntimeException e) { displays.end(key); warn(e); return age>=pulse.length; }
            if(age==pulse.length) displays.end(key);
            return age==pulse.length;
        });
    }
    void clear() { displays.clear(); active.clear(); }

    private void draw(Player p, Pulse b, int age) {
        double sin=Math.sin(b.yaw),cos=Math.cos(b.yaw);
        int rgb=SkillArt.of(b.id).color();
        var body=new Particle.DustOptions(Color.fromRGB(rgb),.79f);
        var core=new Particle.DustOptions(Color.fromRGB(0xfff3cb),.48f);
        for(int i=(age/2)%2;i<12;i+=2) {
            Point q=frame(b.id,i,(double)age/b.length);
            p.spawnParticle(Particle.DUST,b.x+cos*q.side-sin*q.forward,b.y+q.up,b.z+sin*q.side+cos*q.forward,
                    1,0,0,0,0,i%5==0?core:body);
        }
    }
    void impact(Cast cast, java.util.UUID target, java.util.function.Function<Life,Player> online) {
        try {
            if (SkillArt.of(cast.skill().id())==null) return;
            Player p=online.apply(cast.life());
            if (p==null) return;
            var victim=p.getWorld().getEntity(target);
            if (!(victim instanceof org.bukkit.entity.LivingEntity v) || !p.canSee(v) || v.isInvisible()
                    || v.getLocation().distanceSquared(p.getLocation())>32*32 || !p.hasLineOfSight(v)) return;
            p.spawnParticle(Particle.ELECTRIC_SPARK,v.getLocation().add(0,v.getHeight()*.55,0),5,.14,.16,.14,.04);
        } catch (RuntimeException e) { warn(e); }
    }
    private static void warn(RuntimeException e) {
        if (!warned) {
            warned=true;
            org.bukkit.Bukkit.getLogger().warning("Ashen cast particles unavailable: "+e.getClass().getSimpleName());
        }
    }
}
