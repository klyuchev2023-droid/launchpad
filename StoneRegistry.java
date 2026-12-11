package com.eternalsnow;

import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtElement;
import net.minecraft.nbt.NbtList;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.PersistentState;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;

/** Все поставленные телепорт-камни мира + избранное каждого игрока. Сохраняется вместе с миром. */
public class StoneRegistry extends PersistentState {
    private static final String KEY = "eternalsnow_stone_registry";
    public static final PersistentState.Type<StoneRegistry> TYPE =
            new PersistentState.Type<>(StoneRegistry::new, StoneRegistry::load, null);

    public static class Entry {
        public final int num;
        public final String dim;
        public final long pos;
        public String name;

        public Entry(int num, String dim, long pos, String name) {
            this.num = num;
            this.dim = dim;
            this.pos = pos;
            this.name = name;
        }
    }

    private final TreeMap<Integer, Entry> stones = new TreeMap<>();
    private final Map<UUID, Set<Integer>> favs = new HashMap<>();

    public static StoneRegistry get(MinecraftServer server) {
        return server.getOverworld().getPersistentStateManager().getOrCreate(TYPE, KEY);
    }

    public static String dimOf(World world) {
        return world.getRegistryKey().getValue().toString();
    }

    /** Новый камень получает наименьший свободный номер: 1, 2, 3... */
    public Entry add(String dim, long pos) {
        Entry old = byPos(dim, pos);
        if (old != null) return old;
        int n = 1;
        while (stones.containsKey(n)) n++;
        Entry e = new Entry(n, dim, pos, "");
        stones.put(n, e);
        markDirty();
        return e;
    }

    public void remove(String dim, long pos) {
        Entry e = byPos(dim, pos);
        if (e == null) return;
        stones.remove(e.num);
        for (Set<Integer> s : favs.values()) s.remove(e.num);
        markDirty();
    }

    public Entry byPos(String dim, long pos) {
        for (Entry e : stones.values()) {
            if (e.pos == pos && e.dim.equals(dim)) return e;
        }
        return null;
    }

    public Entry byNum(int num) {
        return stones.get(num);
    }

    public Collection<Entry> all() {
        return stones.values();
    }

    public void rename(int num, String name) {
        Entry e = stones.get(num);
        if (e == null) return;
        e.name = name;
        markDirty();
    }

    public Set<Integer> favs(UUID player) {
        return favs.getOrDefault(player, new HashSet<>());
    }

    public void toggleFav(UUID player, int num) {
        if (!stones.containsKey(num)) return;
        Set<Integer> s = favs.computeIfAbsent(player, k -> new HashSet<>());
        if (!s.remove(num)) s.add(num);
        markDirty();
    }

    @Override
    public NbtCompound writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        NbtList l = new NbtList();
        for (Entry e : stones.values()) {
            NbtCompound c = new NbtCompound();
            c.putInt("num", e.num);
            c.putString("dim", e.dim);
            c.putLong("pos", e.pos);
            c.putString("name", e.name);
            l.add(c);
        }
        nbt.put("stones", l);

        NbtList f = new NbtList();
        for (Map.Entry<UUID, Set<Integer>> en : favs.entrySet()) {
            NbtCompound c = new NbtCompound();
            c.putString("uuid", en.getKey().toString());
            int[] arr = new int[en.getValue().size()];
            int i = 0;
            for (int v : en.getValue()) arr[i++] = v;
            c.putIntArray("nums", arr);
            f.add(c);
        }
        nbt.put("favs", f);
        return nbt;
    }

    public static StoneRegistry load(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        StoneRegistry r = new StoneRegistry();
        NbtList l = nbt.getList("stones", NbtElement.COMPOUND_TYPE);
        for (int i = 0; i < l.size(); i++) {
            NbtCompound c = l.getCompound(i);
            Entry e = new Entry(c.getInt("num"), c.getString("dim"), c.getLong("pos"), c.getString("name"));
            r.stones.put(e.num, e);
        }
        NbtList f = nbt.getList("favs", NbtElement.COMPOUND_TYPE);
        for (int i = 0; i < f.size(); i++) {
            NbtCompound c = f.getCompound(i);
            try {
                UUID u = UUID.fromString(c.getString("uuid"));
                Set<Integer> s = new HashSet<>();
                for (int v : c.getIntArray("nums")) s.add(v);
                r.favs.put(u, s);
            } catch (IllegalArgumentException ignored) {
            }
        }
        return r;
    }
}
