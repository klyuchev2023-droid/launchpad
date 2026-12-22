package com.stardrift;

import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.world.World;

/** Туманный осколок: ПКМ даёт ночное зрение на 30 секунд, один осколок на одно использование. */
public class DriftShardItem extends Item {
    public DriftShardItem(Settings settings) {
        super(settings);
    }

    @Override
    public ActionResult use(World world, PlayerEntity user, Hand hand) {
        if (!world.isClient) {
            user.addStatusEffect(new StatusEffectInstance(StatusEffects.NIGHT_VISION, 600, 0));
            ItemStack stack = user.getStackInHand(hand);
            stack.decrementUnlessCreative(1, user);
        }
        return ActionResult.SUCCESS;
    }
}
