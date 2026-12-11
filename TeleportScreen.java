package com.eternalsnow;

import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.text.Text;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** Меню телепорт-камней: карта-созвездие с пронумерованными камнями, вкладки миров, поиск, имена, избранное. */
public class TeleportScreen extends Screen {
    private static final String[] TAB_NAMES = {"Верхний мир", "Ад", "Эндермир", "Другие"};
    private static final int[] TAB_COLORS = {0xFF7CD4FF, 0xFFFF7A59, 0xFFC9A8FF, 0xFFA0A8C8};
    private static final int[] TAB_BG = {0xFF1B2158, 0xFF4A1D1D, 0xFF2E1A52, 0xFF1F2430};
    private static final int COLS = 6;
    private static final int RADIUS = 13;

    private Payloads.OpenMenu data;
    private int tab;
    private int selNum;
    private int page;
    private String search = "";

    private TextFieldWidget nameField;
    private TextFieldWidget searchField;
    private ButtonWidget goBtn;
    private ButtonWidget favBtn;
    private ButtonWidget prevBtn;
    private ButtonWidget nextBtn;

    private final List<int[]> hit = new ArrayList<>(); // {num, x, y}
    private int[][] stars = new int[0][];
    private int cardX, cardY, cardW, areaTop, areaBottom;

    public TeleportScreen(Payloads.OpenMenu data) {
        super(Text.literal("Телепорт-камни"));
        this.data = data;
        this.selNum = data.current();
        Payloads.Stone cur = find(data.current());
        this.tab = cur == null ? 0 : tabOf(cur.dim());
    }

    /** Сервер прислал свежий список (после переименования или избранного). */
    public void update(Payloads.OpenMenu fresh) {
        this.data = fresh;
        if (find(selNum) == null) selNum = fresh.current();
        clearAndInit();
    }

    private static int tabOf(String dim) {
        return switch (dim) {
            case "minecraft:overworld" -> 0;
            case "minecraft:the_nether" -> 1;
            case "minecraft:the_end" -> 2;
            default -> 3;
        };
    }

    private Payloads.Stone find(int num) {
        for (Payloads.Stone s : data.stones()) {
            if (s.num() == num) return s;
        }
        return null;
    }

    private int count(int t) {
        int n = 0;
        for (Payloads.Stone s : data.stones()) {
            if (tabOf(s.dim()) == t) n++;
        }
        return n;
    }

    private boolean isFav(int num) {
        return data.favs().contains(num);
    }

    private int rows() {
        return (areaBottom - areaTop) >= 130 ? 2 : 1;
    }

    private List<Payloads.Stone> filtered() {
        Set<Integer> favs = new HashSet<>(data.favs());
        String q = search.trim().toLowerCase();
        List<Payloads.Stone> out = new ArrayList<>();
        for (Payloads.Stone s : data.stones()) {
            if (tabOf(s.dim()) != tab) continue;
            if (!q.isEmpty() && !String.valueOf(s.num()).equals(q) && !s.name().toLowerCase().contains(q)) continue;
            out.add(s);
        }
        out.sort((a, b) -> {
            boolean fa = favs.contains(a.num());
            boolean fb = favs.contains(b.num());
            if (fa != fb) return fa ? -1 : 1;
            return Integer.compare(a.num(), b.num());
        });
        return out;
    }

    private void selectFirstOfTab() {
        List<Payloads.Stone> f = filtered();
        if (!f.isEmpty()) selNum = f.get(0).num();
    }

    @Override
    protected void init() {
        Random r = new Random(7);
        stars = new int[70][3];
        for (int[] s : stars) {
            s[0] = r.nextInt(Math.max(1, width));
            s[1] = r.nextInt(Math.max(1, height));
            s[2] = 60 + r.nextInt(140);
        }

        cardW = Math.min(340, width - 24);
        cardX = width / 2 - cardW / 2;
        cardY = height - 66;
        areaTop = 62;
        areaBottom = cardY - 24;

        // вкладки миров
        List<Integer> tabs = new ArrayList<>(List.of(0, 1, 2));
        if (count(3) > 0) tabs.add(3);
        int tw = 88, gap = 4;
        int total = tabs.size() * tw + (tabs.size() - 1) * gap;
        int x = width / 2 - total / 2;
        for (int t : tabs) {
            final int tt = t;
            addDrawableChild(ButtonWidget.builder(Text.literal(TAB_NAMES[t] + " " + count(t)), b -> {
                tab = tt;
                page = 0;
                selectFirstOfTab();
                clearAndInit();
            }).dimensions(x, 12, tw, 18).build());
            x += tw + gap;
        }

        // поиск
        searchField = new TextFieldWidget(textRenderer, width / 2 - 70, 34, 140, 18, Text.literal("Поиск"));
        searchField.setPlaceholder(Text.literal("Поиск: номер или имя"));
        searchField.setMaxLength(20);
        searchField.setText(search);
        searchField.setChangedListener(s -> {
            search = s;
            page = 0;
        });
        addDrawableChild(searchField);

        // страницы
        int midY = areaTop + (areaBottom - areaTop) / 2 - 10;
        prevBtn = addDrawableChild(ButtonWidget.builder(Text.literal("<"), b -> page = Math.max(0, page - 1))
                .dimensions(6, midY, 16, 20).build());
        nextBtn = addDrawableChild(ButtonWidget.builder(Text.literal(">"), b -> page++)
                .dimensions(width - 22, midY, 16, 20).build());

        // карточка выбранного камня
        Payloads.Stone sel = find(selNum);
        nameField = new TextFieldWidget(textRenderer, cardX + 58, cardY + 8, cardW - 58 - 36, 18, Text.literal("Имя"));
        nameField.setMaxLength(20);
        nameField.setPlaceholder(Text.literal("Имя камня (Enter - сохранить)"));
        nameField.setText(sel == null ? "" : sel.name());
        addDrawableChild(nameField);

        favBtn = addDrawableChild(ButtonWidget.builder(Text.literal(isFav(selNum) ? "★" : "☆"), b ->
                ClientPlayNetworking.send(new Payloads.FavReq(selNum)))
                .dimensions(cardX + cardW - 28, cardY + 8, 20, 18).build());

        goBtn = addDrawableChild(ButtonWidget.builder(Text.literal("Телепортироваться"), b -> {
            if (selNum != data.current()) {
                ClientPlayNetworking.send(new Payloads.TeleportReq(selNum));
                close();
            }
        }).dimensions(cardX + 58, cardY + 32, cardW - 58 - 8, 18).build());
        goBtn.active = selNum != data.current();
    }

    private void saveName() {
        ClientPlayNetworking.send(new Payloads.RenameReq(selNum, nameField.getText()));
    }

    private void choose(int num) {
        selNum = num;
        Payloads.Stone s = find(num);
        nameField.setText(s == null ? "" : s.name());
        favBtn.setMessage(Text.literal(isFav(num) ? "★" : "☆"));
        goBtn.active = num != data.current();
    }

    @Override
    public void renderBackground(DrawContext ctx, int mouseX, int mouseY, float delta) {
        ctx.fillGradient(0, 0, width, height, TAB_BG[tab], 0xFF04050C);
        for (int[] s : stars) {
            int a = s[2] << 24 | 0xFFFFFF;
            ctx.fill(s[0], s[1], s[0] + 1, s[1] + 1, a);
        }
    }

    @Override
    public void render(DrawContext ctx, int mouseX, int mouseY, float delta) {
        // фон рисуем сами (в некоторых версиях super.render его не вызывает); повторный вызов безвреден
        renderBackground(ctx, mouseX, mouseY, delta);
        super.render(ctx, mouseX, mouseY, delta);
        hit.clear();

        List<Payloads.Stone> all = filtered();
        int per = COLS * rows();
        int pages = Math.max(1, (all.size() + per - 1) / per);
        if (page >= pages) page = pages - 1;
        prevBtn.active = page > 0;
        nextBtn.active = page < pages - 1;
        int from = page * per;
        int to = Math.min(all.size(), from + per);
        List<Payloads.Stone> vis = all.subList(from, to);

        int cx = width / 2;
        int gap = Math.min(76, (width - 100) / COLS);
        int[][] pos = new int[vis.size()][2];
        for (int i = 0; i < vis.size(); i++) {
            int col = i % COLS;
            int row = i / COLS;
            pos[i][0] = cx - (COLS - 1) * gap / 2 + col * gap;
            pos[i][1] = areaTop + 24 + row * 56 + (col % 2) * 12;
        }

        // линии между камнями
        for (int i = 0; i < vis.size(); i++) {
            if (i + 1 < vis.size() && (i + 1) % COLS != 0) {
                line(ctx, pos[i], pos[i + 1], vis.get(i).num() == selNum || vis.get(i + 1).num() == selNum);
            }
            if (i + COLS < vis.size()) {
                line(ctx, pos[i], pos[i + COLS], vis.get(i).num() == selNum || vis.get(i + COLS).num() == selNum);
            }
        }

        // камни
        int color = TAB_COLORS[tab];
        for (int i = 0; i < vis.size(); i++) {
            Payloads.Stone s = vis.get(i);
            int x = pos[i][0], y = pos[i][1];
            if (s.num() == selNum) circle(ctx, x, y, RADIUS + 3, 0xFFFFFFFF);
            circle(ctx, x, y, RADIUS, 0xFF0B0F24);
            circle(ctx, x, y, RADIUS - 2, color);
            String n = String.valueOf(s.num());
            ctx.drawText(textRenderer, n, x - textRenderer.getWidth(n) / 2, y - 4, 0xFF0B0F24, false);
            if (isFav(s.num())) ctx.drawText(textRenderer, "★", x + RADIUS - 6, y - RADIUS - 4, 0xFFFFD35A, true);
            if (s.num() == data.current()) {
                String t = "Вы здесь";
                ctx.drawText(textRenderer, t, x - textRenderer.getWidth(t) / 2, y - RADIUS - 12, 0xFFFFFFFF, true);
            }
            if (!s.name().isEmpty()) {
                String nm = textRenderer.trimToWidth(s.name(), gap - 6);
                ctx.drawText(textRenderer, nm, x - textRenderer.getWidth(nm) / 2, y + RADIUS + 5, 0xFFB4BCE6, true);
            }
            hit.add(new int[]{s.num(), x, y});
        }
        if (vis.isEmpty()) {
            ctx.drawCenteredTextWithShadow(textRenderer, Text.literal("Здесь пока нет камней"), cx, areaTop + 40, 0xFFB4BCE6);
        }
        if (pages > 1) {
            String p = (page + 1) + " / " + pages;
            ctx.drawCenteredTextWithShadow(textRenderer, Text.literal(p), cx, areaBottom - 6, 0xFF9AA4D6);
        }

        // карточка выбранного камня
        Payloads.Stone sel = find(selNum);
        ctx.fill(cardX, cardY, cardX + cardW, cardY + 58, 0xE00E1230);
        ctx.drawBorder(cardX, cardY, cardW, 58, 0x80A0AAFF);
        ctx.drawText(textRenderer, "№" + selNum, cardX + 8, cardY + 13, 0xFFFFFFFF, true);
        if (sel != null) {
            int sc = TAB_COLORS[tabOf(sel.dim())];
            circle(ctx, cardX + 14, cardY + 37, 4, sc);
            String info = TAB_NAMES[tabOf(sel.dim())] + "  X " + sel.x() + "  Y " + sel.y() + "  Z " + sel.z() + "  ·  " + distText(sel);
            ctx.drawCenteredTextWithShadow(textRenderer, Text.literal(textRenderer.trimToWidth(info, width - 16)), cx, cardY - 12, 0xFFB4BCE6);
        }
        ctx.drawText(textRenderer, "Esc - назад", 8, height - 12, 0xFF9AA4D6, true);
    }

    private String distText(Payloads.Stone s) {
        Payloads.Stone cur = find(data.current());
        if (cur == null) return "";
        if (s.num() == cur.num()) return "Вы стоите здесь";
        if (!s.dim().equals(cur.dim())) return "Другое измерение";
        double d = Math.sqrt(Math.pow(s.x() - cur.x(), 2) + Math.pow(s.y() - cur.y(), 2) + Math.pow(s.z() - cur.z(), 2));
        return "Расстояние: " + Math.round(d) + " бл.";
    }

    private static void circle(DrawContext ctx, int cx, int cy, int r, int color) {
        for (int dy = -r; dy <= r; dy++) {
            int dx = (int) Math.sqrt((double) r * r - (double) dy * dy);
            ctx.fill(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color);
        }
    }

    private static void line(DrawContext ctx, int[] a, int[] b, boolean active) {
        int dx = b[0] - a[0], dy = b[1] - a[1];
        int steps = Math.max(Math.abs(dx), Math.abs(dy));
        int c = active ? 0xCCFFFFFF : 0x66AAB4FF;
        for (int i = 0; i <= steps; i++) {
            int x = a[0] + dx * i / Math.max(1, steps);
            int y = a[1] + dy * i / Math.max(1, steps);
            ctx.fill(x, y, x + 1, y + 1, c);
        }
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        if (button == 0) {
            for (int[] h : hit) {
                if (Math.hypot(mx - h[1], my - h[2]) <= RADIUS + 2) {
                    choose(h[0]);
                    return true;
                }
            }
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (nameField != null && nameField.isFocused() && (keyCode == 257 || keyCode == 335)) {
            saveName();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
