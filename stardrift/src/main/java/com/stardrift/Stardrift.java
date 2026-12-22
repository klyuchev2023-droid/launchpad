package com.stardrift;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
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
    public static final Item NEBULA_DUST = registerItem("nebula_dust", new Item(new Item.Settings()));
    public static final Item COMET_FRAGMENT = registerItem("comet_fragment", new Item(new Item.Settings()));
    public static final Item STAR_SALT = registerItem("star_salt", new Item(new Item.Settings()));
    public static final Item AURORA_GLASS = registerItem("aurora_glass", new Item(new Item.Settings()));
    public static final Item LUNAR_PEARL_DUST = registerItem("lunar_pearl_dust", new Item(new Item.Settings()));
    public static final Item COSMIC_SAND = registerItem("cosmic_sand", new Item(new Item.Settings()));
    public static final Item ION_CRYSTAL = registerItem("ion_crystal", new Item(new Item.Settings()));
    public static final Item METEOR_IRON = registerItem("meteor_iron", new Item(new Item.Settings()));
    public static final Item GALAXY_GEM = registerItem("galaxy_gem", new Item(new Item.Settings()));
    public static final Item PULSAR_CORE = registerItem("pulsar_core", new PulsarCoreItem(new Item.Settings().maxCount(1)));
    public static final Item ECLIPSE_SHARD = registerItem("eclipse_shard", new Item(new Item.Settings()));
    public static final Item ORBIT_WIRE = registerItem("orbit_wire", new Item(new Item.Settings()));

    public static final Item STARDUST_FLAKE = registerItem("stardust_flake", new Item(new Item.Settings()));
    public static final Item NOVA_SHELL = registerItem("nova_shell", new Item(new Item.Settings()));
    public static final Item QUASAR_DUST = registerItem("quasar_dust", new Item(new Item.Settings()));
    public static final Item VOID_CINDER = registerItem("void_cinder", new Item(new Item.Settings()));
    public static final Item LUMEN_MOSS = registerItem("lumen_moss", new Item(new Item.Settings()));
    public static final Item CRATER_STONE = registerItem("crater_stone", new Item(new Item.Settings()));
    public static final Item PRISM_SHARD = registerItem("prism_shard", new Item(new Item.Settings()));
    public static final Item SOLAR_FLARE = registerItem("solar_flare", new Item(new Item.Settings()));
    public static final Item FROST_NEBULA = registerItem("frost_nebula", new Item(new Item.Settings()));
    public static final Item STARLIT_THREAD = registerItem("starlit_thread", new Item(new Item.Settings()));
    public static final Item METEOR_PEBBLE = registerItem("meteor_pebble", new Item(new Item.Settings()));
    public static final Item DARK_MATTER = registerItem("dark_matter", new Item(new Item.Settings()));
    public static final Item NEBULA_QUARTZ = registerItem("nebula_quartz", new Item(new Item.Settings()));
    public static final Item COMET_ASH = registerItem("comet_ash", new Item(new Item.Settings()));
    public static final Item LUMINA_PETAL = registerItem("lumina_petal", new Item(new Item.Settings()));
    public static final Item VORTEX_COIL = registerItem("vortex_coil", new Item(new Item.Settings()));
    public static final Item RIFT_GLASS = registerItem("rift_glass", new Item(new Item.Settings()));
    public static final Item ORBIT_BEAD = registerItem("orbit_bead", new Item(new Item.Settings()));
    public static final Item EMBER_SALT = registerItem("ember_salt", new Item(new Item.Settings()));
    public static final Item PULSE_GEL = registerItem("pulse_gel", new Item(new Item.Settings()));
    public static final Item ASTRAL_BONE = registerItem("astral_bone", new Item(new Item.Settings()));
    public static final Item VOID_WING_SCALE = registerItem("void_wing_scale", new Item(new Item.Settings()));
    public static final Item HALO_RING = registerItem("halo_ring", new Item(new Item.Settings()));
    public static final Item ZODIAC_CHIP = registerItem("zodiac_chip", new Item(new Item.Settings()));
    public static final Item CELESTIAL_INK = registerItem("celestial_ink", new Item(new Item.Settings()));
    public static final Item NEBULA_LEAF = registerItem("nebula_leaf", new Item(new Item.Settings()));
    public static final Item ORBIT_GEAR = registerItem("orbit_gear", new Item(new Item.Settings()));
    public static final Item ION_DUST = registerItem("ion_dust", new Item(new Item.Settings()));
    public static final Item ECLIPSE_INK = registerItem("eclipse_ink", new Item(new Item.Settings()));
    public static final Item LUNAR_LENS = registerItem("lunar_lens", new Item(new Item.Settings()));
    public static final Item DRIFT_FEATHER = registerItem("drift_feather", new Item(new Item.Settings()));
    public static final Item COMET_CANDLE = registerItem("comet_candle", new Item(new Item.Settings()));
    public static final Item NOVA_SEED = registerItem("nova_seed", new Item(new Item.Settings()));
    public static final Item HALO_DUST = registerItem("halo_dust", new Item(new Item.Settings()));
    public static final Item STAR_TILE = registerItem("star_tile", new Item(new Item.Settings()));
    public static final Item STARLIT_DEW = registerItem("starlit_dew", new Item(new Item.Settings()));
    public static final Block NEBULA_LANTERN = registerBlock("nebula_lantern", new NebulaLantern(
            Block.Settings.create().strength(1.5f).requiresTool().luminance(state -> 14)));

    public static final Item NEBULA_LANTERN_ITEM = registerItem("nebula_lantern",
            new BlockItem(NEBULA_LANTERN, new Item.Settings()));

    public static final EntityType<NebulaWardenEntity> NEBULA_WARDEN = Registry.register(Registries.ENTITY_TYPE,
            Identifier.of("stardrift", "nebula_warden"),
            EntityType.Builder.create(NebulaWardenEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.9f, 2.4f).maxTrackingRange(10).build("nebula_warden"));

    private static Item registerItem(String name, Item item) {
        return Registry.register(Registries.ITEM, Identifier.of("stardrift", name), item);
    }

    private static Block registerBlock(String name, Block block) {
        return Registry.register(Registries.BLOCK, Identifier.of("stardrift", name), block);
    }

    @Override
    public void onInitialize() {
        FabricDefaultAttributeRegistry.register(NEBULA_WARDEN, NebulaWardenEntity.createAttributes());
        ItemGroupEvents.modifyEntriesEvent(ItemGroups.INGREDIENTS).register(entries -> {
            entries.add(DRIFT_SHARD);
            entries.add(NEBULA_INGOT);
            entries.add(CELESTIAL_INK);
            entries.add(NEBULA_LEAF);
            entries.add(ORBIT_GEAR);
            entries.add(ION_DUST);
            entries.add(ECLIPSE_INK);
            entries.add(LUNAR_LENS);
            entries.add(DRIFT_FEATHER);
            entries.add(COMET_CANDLE);
            entries.add(NOVA_SEED);
            entries.add(HALO_DUST);
            entries.add(STAR_TILE);
            entries.add(STARLIT_DEW);
            entries.add(NEBULA_QUARTZ);
            entries.add(COMET_ASH);
            entries.add(LUMINA_PETAL);
            entries.add(VORTEX_COIL);
            entries.add(RIFT_GLASS);
            entries.add(ORBIT_BEAD);
            entries.add(EMBER_SALT);
            entries.add(PULSE_GEL);
            entries.add(ASTRAL_BONE);
            entries.add(VOID_WING_SCALE);
            entries.add(HALO_RING);
            entries.add(ZODIAC_CHIP);
            entries.add(STARDUST_FLAKE);
            entries.add(NOVA_SHELL);
            entries.add(QUASAR_DUST);
            entries.add(VOID_CINDER);
            entries.add(LUMEN_MOSS);
            entries.add(CRATER_STONE);
            entries.add(PRISM_SHARD);
            entries.add(SOLAR_FLARE);
            entries.add(FROST_NEBULA);
            entries.add(STARLIT_THREAD);
            entries.add(METEOR_PEBBLE);
            entries.add(DARK_MATTER);
            entries.add(NEBULA_DUST);
            entries.add(COMET_FRAGMENT);
            entries.add(STAR_SALT);
            entries.add(AURORA_GLASS);
            entries.add(LUNAR_PEARL_DUST);
            entries.add(COSMIC_SAND);
            entries.add(ION_CRYSTAL);
            entries.add(METEOR_IRON);
            entries.add(GALAXY_GEM);
            entries.add(PULSAR_CORE);
            entries.add(ECLIPSE_SHARD);
            entries.add(ORBIT_WIRE);
        });
        ItemGroupEvents.modifyEntriesEvent(ItemGroups.FUNCTIONAL).register(entries -> entries.add(NEBULA_LANTERN_ITEM));
    }
}
