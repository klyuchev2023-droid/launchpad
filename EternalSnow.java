package com.eternalsnow;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.MapColor;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroups;
import net.minecraft.item.TallBlockItem;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.util.Identifier;

public class EternalSnow implements ModInitializer {
    public static final Block TELEPORT_STONE = Registry.register(Registries.BLOCK,
            Identifier.of("eternalsnow", "teleport_stone"),
            new TeleportStoneBlock(AbstractBlock.Settings.create()
                    .mapColor(MapColor.GRAY)
                    .strength(3.0f, 15.0f)
                    .sounds(BlockSoundGroup.STONE)));

    public static final Item TELEPORT_STONE_ITEM = Registry.register(Registries.ITEM,
            Identifier.of("eternalsnow", "teleport_stone"),
            new TallBlockItem(TELEPORT_STONE, new Item.Settings()));

    @Override
    public void onInitialize() {
        StoneNet.init();
        ItemGroupEvents.modifyEntriesEvent(ItemGroups.FUNCTIONAL)
                .register(entries -> entries.add(TELEPORT_STONE_ITEM));
    }
}
