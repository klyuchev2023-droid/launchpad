package com.eternalsnow;

import com.mojang.serialization.MapCodec;
import net.minecraft.block.BlockState;
import net.minecraft.block.TallPlantBlock;
import net.minecraft.block.enums.DoubleBlockHalf;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.ActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.BlockView;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

/** Телепорт-камень высотой в 2 блока. ПКМ открывает меню со всеми камнями. */
public class TeleportStoneBlock extends TallPlantBlock {
    public static final MapCodec<TeleportStoneBlock> CODEC = createCodec(TeleportStoneBlock::new);

    public TeleportStoneBlock(Settings settings) {
        super(settings);
    }

    @Override
    public MapCodec<? extends TallPlantBlock> getCodec() {
        return CODEC;
    }

    /** Ставится на любую поверхность, не только на землю. */
    @Override
    protected boolean canPlantOnTop(BlockState floor, BlockView world, BlockPos pos) {
        return true;
    }

    @Override
    public void onPlaced(World world, BlockPos pos, BlockState state, @Nullable LivingEntity placer, ItemStack stack) {
        super.onPlaced(world, pos, state, placer, stack);
        if (world instanceof ServerWorld sw) {
            StoneRegistry.get(sw.getServer()).add(StoneRegistry.dimOf(world), pos.asLong());
        }
    }

    @Override
    protected void onStateReplaced(BlockState state, World world, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.isOf(newState.getBlock())
                && state.get(HALF) == DoubleBlockHalf.LOWER
                && world instanceof ServerWorld sw) {
            StoneRegistry.get(sw.getServer()).remove(StoneRegistry.dimOf(world), pos.asLong());
        }
        super.onStateReplaced(state, world, pos, newState, moved);
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!(world instanceof ServerWorld sw) || !(player instanceof ServerPlayerEntity sp)) {
            return ActionResult.SUCCESS;
        }
        BlockPos low = state.get(HALF) == DoubleBlockHalf.UPPER ? pos.down() : pos;
        StoneRegistry reg = StoneRegistry.get(sw.getServer());
        // камень мог появиться до реестра (например, командой /setblock): регистрируем на лету
        StoneRegistry.Entry e = reg.add(StoneRegistry.dimOf(world), low.asLong());
        sw.spawnParticles(ParticleTypes.ENCHANT, low.getX() + 0.5, low.getY() + 1.5, low.getZ() + 0.5, 30, 0.4, 0.9, 0.4, 0.5);
        StoneNet.sendMenu(sp, e.num);
        return ActionResult.SUCCESS;
    }
}
