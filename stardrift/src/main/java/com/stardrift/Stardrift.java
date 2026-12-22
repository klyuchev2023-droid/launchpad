package com.stardrift;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.block.Block;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroups;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.util.Identifier;

public class Stardrift implements ModInitializer {
    public static final Item DRIFT_SHARD = registerItem("drift_shard", new DriftShardItem(new Item.Settings().maxCount(16)));
    public static final Item NEBULA_INGOT = registerItem("nebula_ingot", new Item(new Item.Settings()));

    public static final Block NEBULA_LANTERN = registerBlock("nebula_lantern", new NebulaLantern(
            Block.Settings.create().strength(1.5f).requiresTool().luminance(state -> 14)));

    public static final Item NEBULA_LANTERN_ITEM = registerItem("nebula_lantern",
            new BlockItem(NEBULA_LANTERN, new Item.Settings()));

    private static Item registerItem(String name, Item item) {
        return Registry.register(Registries.ITEM, Identifier.of("stardrift", name), item);
    }

    private static Block registerBlock(String name, Block block) {
        return Registry.register(Registries.BLOCK, Identifier.of("stardrift", name), block);
    }

    @Override
    public void onInitialize() {
        ItemGroupEvents.modifyEntriesEvent(ItemGroups.INGREDIENTS).register(entries -> {
            entries.add(DRIFT_SHARD);
            entries.add(NEBULA_INGOT);
        });
        ItemGroupEvents.modifyEntriesEvent(ItemGroups.FUNCTIONAL).register(entries -> entries.add(NEBULA_LANTERN_ITEM));
    }
}
