package com.stardrift;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.boss.ServerBossBar;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.math.Box;
import net.minecraft.world.World;

import java.util.List;

/** Туманный страж: ближний бой и раз в 8 секунд импульс, который отталкивает и бьёт игроков рядом. */
public class NebulaWardenEntity extends HostileEntity {
    private final ServerBossBar bossBar;
    private int ticks = 0;

    public NebulaWardenEntity(EntityType<? extends HostileEntity> type, World world) {
        super(type, world);
        this.bossBar = new ServerBossBar(Text.translatable("entity.stardrift.nebula_warden"),
                BossBar.Color.PURPLE, BossBar.Style.PROGRESS);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return MobEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 150.0)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 12.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.28)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 40.0)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 0.8);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(1, new MeleeAttackGoal(this, 1.0, false));
        this.goalSelector.add(2, new WanderAroundFarGoal(this, 0.8));
        this.goalSelector.add(3, new LookAtEntityGoal(this, PlayerEntity.class, 16.0f));
        this.goalSelector.add(4, new LookAroundGoal(this));
        this.targetSelector.add(1, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    protected void mobTick() {
        super.mobTick();
        bossBar.setPercent(getHealth() / getMaxHealth());
        ticks++;
        if (ticks % 160 == 0 && getTarget() != null) {
            pulse();
        }
    }

    private void pulse() {
        if (!(getWorld() instanceof ServerWorld sw)) return;
        sw.spawnParticles(ParticleTypes.END_ROD, getX(), getY() + 1.0, getZ(), 60, 3.0, 0.5, 3.0, 0.05);
        sw.playSound(null, getBlockPos(), net.minecraft.sound.SoundEvents.ENTITY_WARDEN_SONIC_BOOM,
                net.minecraft.sound.SoundCategory.HOSTILE, 1.5f, 1.2f);
        Box area = getBoundingBox().expand(4.0);
        List<PlayerEntity> near = getWorld().getEntitiesByClass(PlayerEntity.class, area, p -> true);
        for (PlayerEntity p : near) {
            p.damage(getWorld().getDamageSources().mobAttack(this), 6.0f);
            double dx = p.getX() - getX();
            double dz = p.getZ() - getZ();
            double len = Math.max(0.001, Math.sqrt(dx * dx + dz * dz));
            p.addVelocity(dx / len * 0.9, 0.4, dz / len * 0.9);
            p.velocityModified = true;
        }
    }

    @Override
    public void onStartedTrackingBy(ServerPlayerEntity player) {
        super.onStartedTrackingBy(player);
        bossBar.addPlayer(player);
    }

    @Override
    public void onStoppedTrackingBy(ServerPlayerEntity player) {
        super.onStoppedTrackingBy(player);
        bossBar.removePlayer(player);
    }

    @Override
    public void onDeath(DamageSource source) {
        super.onDeath(source);
        bossBar.setVisible(false);
    }
}
