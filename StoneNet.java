package com.eternalsnow;

import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.passive.TameableEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/** Серверная логика меню: список камней, телепорт, имена, избранное. */
public final class StoneNet {
    private StoneNet() {
    }

    /** Игрок -> номер камня, у которого он открыл меню (защита от запросов издалека). */
    private static final Map<UUID, Integer> OPEN = new HashMap<>();
    private static final double MAX_DIST = 24.0;

    public static void init() {
        Payloads.register();
        ServerPlayNetworking.registerGlobalReceiver(Payloads.TeleportReq.ID,
                (payload, ctx) -> teleport(ctx.player(), payload.num()));
        ServerPlayNetworking.registerGlobalReceiver(Payloads.RenameReq.ID,
                (payload, ctx) -> rename(ctx.player(), payload.num(), payload.name()));
        ServerPlayNetworking.registerGlobalReceiver(Payloads.FavReq.ID,
                (payload, ctx) -> favorite(ctx.player(), payload.num()));
    }

    public static void sendMenu(ServerPlayerEntity p, int current) {
        MinecraftServer server = p.getServer();
        if (server == null) return;
        StoneRegistry reg = StoneRegistry.get(server);
        List<Payloads.Stone> list = new ArrayList<>();
        for (StoneRegistry.Entry e : reg.all()) {
            BlockPos bp = BlockPos.fromLong(e.pos);
            list.add(new Payloads.Stone(e.num, e.dim, bp.getX(), bp.getY(), bp.getZ(), e.name));
        }
        OPEN.put(p.getUuid(), current);
        ServerPlayNetworking.send(p, new Payloads.OpenMenu(current, list, new ArrayList<>(reg.favs(p.getUuid()))));
    }

    private static void rename(ServerPlayerEntity p, int num, String raw) {
        Integer open = OPEN.get(p.getUuid());
        MinecraftServer server = p.getServer();
        if (open == null || server == null) return;
        String name = raw == null ? "" : raw.replaceAll("[\\p{Cntrl}§]", "").strip();
        if (name.length() > 20) name = name.substring(0, 20);
        StoneRegistry reg = StoneRegistry.get(server);
        reg.rename(num, name);
        sendMenu(p, open);
    }

    private static void favorite(ServerPlayerEntity p, int num) {
        Integer open = OPEN.get(p.getUuid());
        MinecraftServer server = p.getServer();
        if (open == null || server == null) return;
        StoneRegistry.get(server).toggleFav(p.getUuid(), num);
        sendMenu(p, open);
    }

    private static void teleport(ServerPlayerEntity p, int num) {
        Integer from = OPEN.get(p.getUuid());
        MinecraftServer server = p.getServer();
        if (from == null || server == null) return;
        StoneRegistry reg = StoneRegistry.get(server);

        StoneRegistry.Entry src = reg.byNum(from);
        if (src == null
                || !src.dim.equals(StoneRegistry.dimOf(p.getWorld()))
                || p.getBlockPos().getSquaredDistance(BlockPos.fromLong(src.pos)) > MAX_DIST * MAX_DIST) {
            return; // отошёл от камня или камень сломан
        }
        StoneRegistry.Entry dst = reg.byNum(num);
        if (dst == null) {
            p.sendMessage(Text.literal("Этого камня больше нет."), true);
            return;
        }
        if (dst.num == src.num) return;

        ServerWorld tw = server.getWorld(RegistryKey.of(RegistryKeys.WORLD, Identifier.of(dst.dim)));
        if (tw == null) return;
        BlockPos spot = findSafe(tw, BlockPos.fromLong(dst.pos));
        if (spot == null) {
            p.sendMessage(Text.literal("Рядом с камнем №" + num + " нет безопасного места."), true);
            return;
        }

        ServerWorld sw = (ServerWorld) p.getWorld();
        // питомцы (ручные, не сидящие) рядом с игроком идут с ним
        List<TameableEntity> pets = sw.getEntitiesByClass(TameableEntity.class,
                p.getBoundingBox().expand(10.0),
                e -> e.isTamed() && p.getUuid().equals(e.getOwnerUuid()) && !e.isInSittingPose());

        // эффект отправления
        sw.spawnParticles(ParticleTypes.PORTAL, p.getX(), p.getY() + 1.0, p.getZ(), 48, 0.4, 0.8, 0.4, 0.15);
        sw.playSound(null, p.getBlockPos(), SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.PLAYERS, 1.0f, 1.0f);

        double x = spot.getX() + 0.5, y = spot.getY(), z = spot.getZ() + 0.5;
        p.teleport(tw, x, y, z, Set.of(), p.getYaw(), p.getPitch());
        for (TameableEntity pet : pets) {
            pet.teleport(tw, x, y, z, Set.of(), pet.getYaw(), pet.getPitch());
        }

        // эффект прибытия
        tw.spawnParticles(ParticleTypes.REVERSE_PORTAL, x, y + 1.0, z, 48, 0.4, 0.8, 0.4, 0.1);
        tw.playSound(null, spot, SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.PLAYERS, 1.0f, 1.0f);
        OPEN.remove(p.getUuid());
    }

    /** Ищет свободное безопасное место возле камня (ближайшее первым). */
    private static BlockPos findSafe(ServerWorld w, BlockPos stone) {
        List<int[]> offs = new ArrayList<>();
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                if (dx != 0 || dz != 0) offs.add(new int[]{dx, dz});
            }
        }
        offs.sort(Comparator.comparingInt(o -> o[0] * o[0] + o[1] * o[1]));
        int[] dys = {0, 1, -1, 2, -2};
        for (int[] o : offs) {
            for (int dy : dys) {
                BlockPos p = stone.add(o[0], dy, o[1]);
                if (isSafe(w, p)) return p;
            }
        }
        return null;
    }

    private static boolean isSafe(ServerWorld w, BlockPos p) {
        if (!w.getWorldBorder().contains(p)) return false;
        BlockState feet = w.getBlockState(p);
        BlockState head = w.getBlockState(p.up());
        BlockState floor = w.getBlockState(p.down());
        if (!feet.getCollisionShape(w, p).isEmpty() || !head.getCollisionShape(w, p.up()).isEmpty()) return false;
        if (!feet.getFluidState().isEmpty() || !head.getFluidState().isEmpty()) return false;
        if (feet.isIn(BlockTags.FIRE) || head.isIn(BlockTags.FIRE)) return false;
        if (!Block.isFaceFullSquare(floor.getCollisionShape(w, p.down()), Direction.UP)) return false;
        return !(floor.isOf(Blocks.MAGMA_BLOCK) || floor.isOf(Blocks.CAMPFIRE) || floor.isOf(Blocks.SOUL_CAMPFIRE));
    }
}
