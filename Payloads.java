package com.eternalsnow;

import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.List;

/** Пакеты между клиентом и сервером. */
public final class Payloads {
    private Payloads() {
    }

    public static void register() {
        PayloadTypeRegistry.playS2C().register(OpenMenu.ID, OpenMenu.CODEC);
        PayloadTypeRegistry.playC2S().register(TeleportReq.ID, TeleportReq.CODEC);
        PayloadTypeRegistry.playC2S().register(RenameReq.ID, RenameReq.CODEC);
        PayloadTypeRegistry.playC2S().register(FavReq.ID, FavReq.CODEC);
    }

    public record Stone(int num, String dim, int x, int y, int z, String name) {
    }

    /** Сервер -> клиент: открыть (или обновить) меню. */
    public record OpenMenu(int current, List<Stone> stones, List<Integer> favs) implements CustomPayload {
        public static final CustomPayload.Id<OpenMenu> ID =
                new CustomPayload.Id<>(Identifier.of("eternalsnow", "open_menu"));
        public static final PacketCodec<PacketByteBuf, OpenMenu> CODEC =
                PacketCodec.of(OpenMenu::write, OpenMenu::read);

        private void write(PacketByteBuf b) {
            b.writeVarInt(current);
            b.writeVarInt(stones.size());
            for (Stone s : stones) {
                b.writeVarInt(s.num());
                b.writeString(s.dim());
                b.writeInt(s.x());
                b.writeInt(s.y());
                b.writeInt(s.z());
                b.writeString(s.name());
            }
            b.writeVarInt(favs.size());
            for (int f : favs) b.writeVarInt(f);
        }

        private static OpenMenu read(PacketByteBuf b) {
            int current = b.readVarInt();
            int n = b.readVarInt();
            List<Stone> stones = new ArrayList<>();
            for (int i = 0; i < n; i++) {
                stones.add(new Stone(b.readVarInt(), b.readString(), b.readInt(), b.readInt(), b.readInt(), b.readString()));
            }
            int m = b.readVarInt();
            List<Integer> favs = new ArrayList<>();
            for (int i = 0; i < m; i++) favs.add(b.readVarInt());
            return new OpenMenu(current, stones, favs);
        }

        @Override
        public CustomPayload.Id<? extends CustomPayload> getId() {
            return ID;
        }
    }

    /** Клиент -> сервер: телепортироваться к камню №num. */
    public record TeleportReq(int num) implements CustomPayload {
        public static final CustomPayload.Id<TeleportReq> ID =
                new CustomPayload.Id<>(Identifier.of("eternalsnow", "teleport"));
        public static final PacketCodec<PacketByteBuf, TeleportReq> CODEC =
                PacketCodec.of((v, b) -> b.writeVarInt(v.num()), b -> new TeleportReq(b.readVarInt()));

        @Override
        public CustomPayload.Id<? extends CustomPayload> getId() {
            return ID;
        }
    }

    /** Клиент -> сервер: переименовать камень. */
    public record RenameReq(int num, String name) implements CustomPayload {
        public static final CustomPayload.Id<RenameReq> ID =
                new CustomPayload.Id<>(Identifier.of("eternalsnow", "rename"));
        public static final PacketCodec<PacketByteBuf, RenameReq> CODEC =
                PacketCodec.of((v, b) -> {
                    b.writeVarInt(v.num());
                    b.writeString(v.name());
                }, b -> new RenameReq(b.readVarInt(), b.readString()));

        @Override
        public CustomPayload.Id<? extends CustomPayload> getId() {
            return ID;
        }
    }

    /** Клиент -> сервер: добавить/убрать камень из избранного. */
    public record FavReq(int num) implements CustomPayload {
        public static final CustomPayload.Id<FavReq> ID =
                new CustomPayload.Id<>(Identifier.of("eternalsnow", "favorite"));
        public static final PacketCodec<PacketByteBuf, FavReq> CODEC =
                PacketCodec.of((v, b) -> b.writeVarInt(v.num()), b -> new FavReq(b.readVarInt()));

        @Override
        public CustomPayload.Id<? extends CustomPayload> getId() {
            return ID;
        }
    }
}
