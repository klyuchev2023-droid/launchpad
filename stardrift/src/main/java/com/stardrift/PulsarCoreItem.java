package com.stardrift;

import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.world.World;

/** Ядро пульсара: ПКМ призывает Туманного стража перед игроком. Расходуется один раз. */
public class PulsarCoreItem extends Item {
    public PulsarCoreItem(Settings settings) {
        super(settings);
    }

    @Override
    public ActionResult use(World world, PlayerEntity user, Hand hand) {
        if (world instanceof ServerWorld sw) {
            Stardrift.NEBULA_WARDEN.spawn(sw, user.getBlockPos().add(3, 0, 0), SpawnReason.SPAWN_ITEM_USE);
            ItemStack stack = user.getStackInHand(hand);
            stack.decrementUnlessCreative(1, user);
        }
        return ActionResult.SUCCESS;
    }
}
