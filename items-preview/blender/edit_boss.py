import re
base='/home/claude/work/mod/eternalsnow/src/main/java/com/eternalsnow/'
def rd(n): return open(base+n,encoding='utf-8').read()
def wr(n,s): open(base+n,'w',encoding='utf-8').write(s)
def cut(s,start,end,new):
    a=s.index(start); b=s.index(end,a)
    return s[:a]+new+s[b:]
def drop(s,sig):
    """remove a method with its javadoc/@Override"""
    i=s.index(sig)
    head=s.rfind('\n\n',0,i)+2
    d=0; j=s.index('{',i)
    while True:
        if s[j]=='{': d+=1
        elif s[j]=='}':
            d-=1
            if d==0: break
        j+=1
    k=j+1
    while k<len(s) and s[k]=='\n': k+=1
    return s[:head]+s[k:]

s=rd('StoneGuardianEntity.java')
s=cut(s,'    private static final int SLAM_TICKS = 24;','    protected BossBar.Color bossColor() {',
'''    private static final TrackedData<Integer> ANIM_TOTAL =
            DataTracker.registerData(StoneGuardianEntity.class, TrackedDataHandlerRegistry.INTEGER);

    private static final int SPAWN_TICKS = 100, ROAR_TICKS = 40;

    protected int phase = 1;
    private int cooldown = 60;
    private BossMoves.Move move;
    private BossMoves.Run run;
    private int moveTick = 0;
    private String lastMove = "";

''')
s=s.replace('builder.add(ANIM_LEFT, 0);','builder.add(ANIM_LEFT, 0);\n        builder.add(ANIM_TOTAL, 1);')
a=s.index('    /** 0 - нет, 1 - удар'); b=s.index('    public static DefaultAttributeContainer.Builder createAttributes()')
s=s[:a]+'''    /** Номер клипа анимации (BossData: 0 - нет, 2 - появление, 3 - удар, 4 - заклинание, 5 - вихрь, 6 - рёв). */
    public int getAnimState() {
        return this.dataTracker.get(ANIM_STATE);
    }

    public int getAnimDuration() {
        return Math.max(1, this.dataTracker.get(ANIM_TOTAL));
    }

    /** Прогресс анимации 0..1. */
    public float getAnimProgress() {
        if (getAnimState() == 0) return 0f;
        return 1.0f - (float) this.dataTracker.get(ANIM_LEFT) / getAnimDuration();
    }

    private void play(int clip, int ticks) {
        this.dataTracker.set(ANIM_STATE, clip);
        this.dataTracker.set(ANIM_TOTAL, ticks);
        this.dataTracker.set(ANIM_LEFT, ticks);
    }

    /** Множитель урона атак. */
    public float power() {
        return phase >= 3 ? 1.25f : 1.0f;
    }

    @Override
    public boolean isInvulnerableTo(DamageSource source) {
        // во время появления босса нельзя бить
        if (this.age <= SPAWN_TICKS && !source.isSourceCreativePlayer()
                && !source.isOf(net.minecraft.entity.damage.DamageTypes.GENERIC_KILL)) {
            return true;
        }
        return super.isInvulnerableTo(source);
    }

    /** Появление: кольца на полу, спираль света, в конце вспышка и имя босса на экране. */
    private void spawnShow(ServerWorld sw, int t) {
        double x = this.getX(), y = this.getY(), z = this.getZ();
        double h = this.getHeight();
        if (t % 2 == 0) {
            double r = 5.0 - 4.0 * Math.min(1.0, t / 70.0);
            for (int i = 0; i < 28; i++) {
                double a = i * Math.PI * 2 / 28 + t * 0.05;
                sw.spawnParticles(ParticleTypes.SOUL_FIRE_FLAME, x + Math.cos(a) * r, y + 0.15, z + Math.sin(a) * r, 1, 0, 0, 0, 0);
            }
            sw.spawnParticles(ParticleTypes.LARGE_SMOKE, x, y + 0.2, z, 5, 1.0, 0.1, 1.0, 0.02);
        }
        if (t < 74) {
            for (int k = 0; k < 3; k++) {
                double a = t * 0.3 + k * Math.PI * 2 / 3;
                double up = (t % 25) / 25.0 * (h + 1);
                sw.spawnParticles(ParticleTypes.END_ROD, x + Math.cos(a) * 2.2, y + up, z + Math.sin(a) * 2.2, 2, 0.05, 0.05, 0.05, 0);
            }
        }
        if (t % 20 == 1 && t < 70) {
            sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WARDEN_HEARTBEAT, SoundCategory.HOSTILE, 3.0f, 0.6f + t * 0.005f);
        }
        if (t == 74) {
            sw.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, x, y + h * 0.4, z, 1, 0, 0, 0, 0);
            sw.spawnParticles(ParticleTypes.FLASH, x, y + h * 0.6, z, 3, 0.5, 0.5, 0.5, 0);
            sw.spawnParticles(ParticleTypes.END_ROD, x, y + h * 0.5, z, 120, 0.3, 0.3, 0.3, 0.4);
            sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_ENDER_DRAGON_GROWL, SoundCategory.HOSTILE, 3.0f, 0.7f);
            for (PlayerEntity pl : playersNear(sw, 40.0)) {
                if (pl instanceof ServerPlayerEntity sp) {
                    sp.networkHandler.sendPacket(new net.minecraft.network.packet.s2c.play.TitleS2CPacket(this.bossName()));
                }
                double dx = pl.getX() - x, dz = pl.getZ() - z;
                double len = Math.max(0.1, Math.hypot(dx, dz));
                if (len < 8.0) {
                    pl.addVelocity(dx / len * 1.1, 0.45, dz / len * 1.1);
                    pl.velocityModified = true;
                }
            }
        }
    }

'''+s[b:]
a=s.index('        if (this.age == 2) {'); b=s.index('    protected List<PlayerEntity> playersNear')
s=s[:a]+'''        if (this.age == 2) {
            play(BossData.SPAWN, SPAWN_TICKS);
            sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_WARDEN_EMERGE, SoundCategory.HOSTILE, 2.0f, 0.8f);
        }
        int left = this.dataTracker.get(ANIM_LEFT);
        if (left > 0) {
            this.getNavigation().stop();
            left--;
            this.dataTracker.set(ANIM_LEFT, left);
            if (getAnimState() == BossData.SPAWN) spawnShow(sw, SPAWN_TICKS - left);
            if (move != null && run != null) run.tick(++moveTick);
            if (left == 0) {
                this.dataTracker.set(ANIM_STATE, 0);
                move = null;
                run = null;
            }
            return;
        }

        if (--cooldown > 0) return;
        LivingEntity target = this.getTarget();
        if (target == null) {
            cooldown = 20;
            return;
        }
        java.util.List<BossMoves.Move> moves = BossMoves.of(
                net.minecraft.registry.Registries.ENTITY_TYPE.getId(this.getType()).getPath());
        BossMoves.Move next = moves.get(random.nextInt(moves.size()));
        if (next.name().equals(lastMove)) next = moves.get((moves.indexOf(next) + 1) % moves.size());
        move = next;
        lastMove = next.name();
        moveTick = 0;
        run = next.start().start(new BossMoves.Ctx(this, sw, target));
        play(next.clip(), next.ticks());
        cooldown = phase == 1 ? 55 : (phase == 2 ? 40 : 28);
        for (PlayerEntity pl : playersNear(sw, 32.0)) {
            pl.sendMessage(Text.literal("⚔ " + next.name()), true);
        }
        sw.playSound(null, this.getBlockPos(), SoundEvents.ENTITY_RAVAGER_ROAR, SoundCategory.HOSTILE, 1.5f, 0.7f);
    }

'''+s[b:]
s=s.replace('''            announce(sw, np);
        }''','''            announce(sw, np);
            if (np > 1 && this.age > SPAWN_TICKS) {
                move = null;
                run = null;
                play(BossData.ROAR, ROAR_TICKS);
                summon(sw, this.getTarget());
            }
        }''',1)
for sig in ['protected void slam(','protected void blink(','protected void rain(']:
    s=drop(s,sig)
s=s.replace('import net.minecraft.entity.LightningEntity;\n','')
wr('StoneGuardianEntity.java',s)

for n,sigs in [('HellLordEntity.java',['protected void slam(','protected void rain(']),
               ('AbyssKeeperEntity.java',['protected void slam(','protected void rain(']),
               ('ExtraBossEntity.java',['protected void slam(','protected void rain(','> effect() {'])]:
    s=rd(n)
    for sig in sigs: s=drop(s,sig)
    wr(n,s)
