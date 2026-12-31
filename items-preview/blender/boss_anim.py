"""Новые анимации боссов: ключевые позы с плавностью (easing) Blender, запечённые по кадрам.
Клипы: 0 покой, 1 ходьба, 2 появление, 3 удар, 4 заклинание, 5 вихрь/особая, 6 ярость."""
import bpy, math, random, mathutils
FRAMES = 40

def all_(o): return [o] + [q for c in o.children if c.type == 'EMPTY' for q in all_(c)]

def roles(boss, root):
    """Кто в модели торс, голова, руки, ноги, плащ и летающие части."""
    bpy.context.view_layer.update()
    inv = root.matrix_world.inverted()
    def centre(o):
        pts = [inv @ (m.matrix_world @ v.co) for e in all_(o) for m in e.children if m.type == 'MESH' for v in m.data.vertices]
        return sum(pts, mathutils.Vector()) / max(len(pts), 1)
    top = [c for c in boss.children if c.type == 'EMPTY']
    torso = max(top, key=lambda c: len(all_(c)))
    head = next((c for c in torso.children if c.name.startswith('HEAD')), None)
    kids = [c for c in torso.children if c.type == 'EMPTY' and c is not head]
    big = [c for c in kids if len(all_(c)) >= 3 and abs(c.location.x) > 6]
    arms = [c for c in big]
    legs = [c for c in top if c is not torso and abs(centre(c).x) > 1.5 and len(all_(c)) == 1 and centre(c).y > 8]
    legs += [c for c in top if c is not torso and len(all_(c)) > 1 and abs(c.location.x) > 5 and c.location.y > 12]
    floats = [c for c in top if c is not torso and c not in legs]
    return torso, head, arms, legs, floats, kids

def keyframes(obj, path, keys, base):
    """keys: [(кадр, смещение или значение, интерполяция)]; значение прибавляется к базе (масштаб - умножается)."""
    for frame, val, ease in keys:
        cur = [b * v if path == 'scale' else b + v for b, v in zip(base, val)]
        setattr(obj, path, cur); obj.keyframe_insert(path, frame=frame)
        interp, easing = ease
        for fc in curves(obj):
            if fc.data_path != path: continue
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < .01: kp.interpolation, kp.easing = interp, easing

def curves(obj):
    ad = obj.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    return [fc for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]

SMOOTH = ('SINE', 'EASE_IN_OUT'); SNAP = ('EXPO', 'EASE_IN'); OUT = ('CUBIC', 'EASE_OUT'); BACK = ('BACK', 'EASE_OUT'); BOUNCE = ('BOUNCE', 'EASE_OUT')

class Clip:
    def __init__(s, objs): s.base = {o: (tuple(o.location), tuple(o.rotation_euler), tuple(o.scale)) for o in objs}; s.objs = objs
    def clear(s):
        for o in s.objs:
            o.animation_data_clear(); o.location, o.rotation_euler, o.scale = s.base[o]
    def k(s, o, frame, loc=None, rot=None, scale=None, ease=SMOOTH):
        if o is None: return
        b = s.base[o]
        if loc is not None: keyframes(o, 'location', [(frame, loc, ease)], b[0])
        if rot is not None: keyframes(o, 'rotation_euler', [(frame, rot, ease)], b[1])
        if scale is not None: keyframes(o, 'scale', [(frame, (scale,) * 3 if isinstance(scale, (int, float)) else scale, ease)], b[2])
    def bake(s, order):
        out = []
        sc = bpy.context.scene
        for f in range(FRAMES):
            sc.frame_set(f); bpy.context.view_layer.update()
            out.append([[*o.location, *o.rotation_euler, *o.scale] for o in order])
        s.clear(); return out

def make(boss_name, boss, root, order, idle):
    """Возвращает список клипов [кадр][узел][9]. Покой берётся из прежней анимации (idle)."""
    torso, head, arms, legs, floats, kids = roles(boss, root)
    c = Clip(order); c.clear()
    base = c.base
    side = {a: (1 if base[a][0][0] > 0 else -1) for a in arms}
    fly = boss_name in ('lich', 'shadow', 'hell')
    seed = random.Random(boss_name)
    extra = [k for k in kids if k not in arms]
    clips = [idle]

    # 1. ходьба: тело пружинит и качается, руки идут в противоход, плащ и мелочи отстают
    for i in range(5):
        f = i * 10; ph = [0, 1, 0, -1, 0][i]; up = [1, -1, 1, -1, 1][i]
        c.k(torso, f, loc=(0, up * (.7 if not fly else 1.6), -1.0), rot=(.09, ph * .12, ph * .06))
        c.k(head, f, rot=(-.06 + up * .03, -ph * .08, -ph * .04))
        for a in arms: c.k(a, f, rot=(ph * side[a] * .55, 0, -side[a] * (.08 + .05 * up)))
        for j, e in enumerate(extra): c.k(e, f, rot=(.1 * up + .06, 0, .07 * ph * (1 if j % 2 else -1)))
    clips.append(c.bake(order))

    # 2. появление: части слетаются вихрем из-под земли, босс собирается, поднимается и ревёт
    for n, part in enumerate([torso] + floats + legs):
        b = base[part][0]
        start = 0 if part is torso else 2 + n % 5
        c.k(part, 0, loc=(0, 30 - min(b[1], 0), 0) if part is torso else (b[0] * 3 + seed.uniform(-14, 14), 20, b[2] * 3 + seed.uniform(-14, 14)),
            rot=(0, seed.uniform(-6, 6), 0), scale=.05 if part is not torso else 1, ease=OUT)
        if part is torso:
            c.k(torso, 14, loc=(0, 14, 0), rot=(.9, -1.2, 0), ease=BACK)
            c.k(torso, 24, loc=(0, 5, -2), rot=(.55, 0, 0), ease=OUT)
            c.k(torso, 30, loc=(0, -3.5 if fly else 0, 1), rot=(-.32, 0, 0), ease=BACK)
            c.k(torso, 34, loc=(0, -3 if fly else 0, 1), rot=(-.28, 0, 0))
            c.k(torso, 39, loc=(0, 0, 0), rot=(0, 0, 0))
        else:
            c.k(part, start, loc=(b[0] * 3, 20, b[2] * 3), scale=.05, ease=OUT)
            c.k(part, start + 16, loc=(0, -6, 0), rot=(0, 0, 0), scale=1.15, ease=BOUNCE)
            c.k(part, start + 26, loc=(0, 0, 0), scale=1, ease=SMOOTH)
    # внутренние части торса прилетают по очереди
    for n, part in enumerate(([head] if head else []) + arms + extra):
        delay = min(2 + n, 18); d = base[part][0]
        away = (d[0] * 2.2 + seed.uniform(-16, 16), seed.uniform(-22, 6), seed.uniform(-20, 20))
        spin = (seed.uniform(-4, 4), seed.uniform(-4, 4), seed.uniform(-4, 4))
        c.k(part, 0, loc=away, rot=spin, scale=.05, ease=OUT); c.k(part, delay, loc=away, rot=spin, scale=.05, ease=('CUBIC', 'EASE_IN_OUT'))
        c.k(part, delay + 12, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, ease=BACK)
    for a in arms:   # победный рык: руки в стороны
        c.k(a, 30, rot=(-2.2, 0, -side[a] * 1.1), ease=BACK); c.k(a, 34, rot=(-2.3, 0, -side[a] * 1.2)); c.k(a, 39, rot=(0, 0, 0))
    if head: c.k(head, 30, rot=(-.6, 0, 0), ease=BACK); c.k(head, 34, rot=(-.55, .15, 0)); c.k(head, 39, rot=(0, 0, 0))
    clips.append(c.bake(order))

    # 3. удар: долгий замах, резкий удар на 27-м кадре, отдача
    def pose(f, t_loc, t_rot, arm=None, hd=None, ease=SMOOTH, leg=None, fl=None):
        if not fly and t_loc[1] < 0: t_loc = (t_loc[0], 1.6, t_loc[2])   # чуть ниже, чтобы не было щели у пояса   # пешие боссы не отрываются от ног
        c.k(torso, f, loc=t_loc, rot=t_rot, ease=ease)
        if head: c.k(head, f, rot=hd or (0, 0, 0), ease=ease)
        for a in arms:
            r = arm(side[a]) if arm else (0, 0, 0)
            c.k(a, f, rot=r, ease=ease)
        for p in floats:
            if fl: c.k(p, f, loc=fl[0], scale=fl[1], ease=ease)
            else: c.k(p, f, loc=(0, 0, 0), scale=1, ease=ease)
    pose(0, (0, 0, 0), (0, 0, 0))
    pose(8, (0, 1, 1), (.18, 0, 0), lambda s: (.5, 0, -s * .2), (.2, 0, 0))
    pose(20, (0, -4, 3), (-.45, 0, 0), lambda s: (-2.9, 0, -s * .35), (-.4, 0, 0), BACK, fl=((0, -9, 0), 1.3))
    pose(23, (0, -4.6, 3.4), (-.5, 0, 0), lambda s: (-3.05, 0, -s * .3), (-.45, 0, 0), SNAP, fl=((0, -10, 0), 1.35))
    pose(27, (0, 6, -7), (.75, 0, 0), lambda s: (-.75, 0, -s * .05), (.45, 0, 0), ('BOUNCE', 'EASE_OUT'), fl=((0, 10, 0), .7))
    pose(32, (0, 4.6, -5), (.55, 0, 0), lambda s: (-.6, 0, -s * .12), (.3, 0, 0), SMOOTH)
    pose(39, (0, 0, 0), (0, 0, 0))
    clips.append(c.bake(order))

    # 4. заклинание: парит, руки описывают дугу и выбрасываются вперёд
    pose(0, (0, 0, 0), (0, 0, 0))
    pose(8, (0, -2, 1), (-.1, .45, 0), lambda s: (-.4, 0, -s * 1.0), (0, -.3, 0))
    pose(18, (0, -5, 2), (-.3, -.25, 0), lambda s: (-2.4, -s * .5, -s * 1.5), (-.35, .2, 0), BACK, fl=((0, -7, 0), 1.5))
    pose(23, (0, -5.5, 2), (-.34, -.3, 0), lambda s: (-2.6, -s * .6, -s * 1.2), (-.4, .2, 0), SNAP, fl=((0, -8, 0), 1.55))
    pose(27, (0, -2, -4), (.28, 0, 0), lambda s: (-1.65, s * .35, s * .12), (.15, 0, 0), BACK, fl=((0, -2, -14), 1.2))
    pose(33, (0, -2, -3), (.22, 0, 0), lambda s: (-1.55, s * .3, s * .08), (.1, 0, 0))
    pose(39, (0, 0, 0), (0, 0, 0))
    clips.append(c.bake(order))

    # 5. особая: полный оборот с раскинутыми руками (вихрь)
    pose(0, (0, 0, 0), (0, 0, 0))
    pose(8, (0, 3, 0), (.3, -.9, 0), lambda s: (-.3, 0, -s * .5), (.2, .4, 0), OUT)
    pose(16, (0, -3, 0), (0, 2.2, .12), lambda s: (-.2, 0, -s * 1.65), (-.1, -.2, 0), OUT, fl=((0, -5, 0), 1.4))
    pose(24, (0, -4, 0), (0, 4.6, -.12), lambda s: (-.2, 0, -s * 1.75), (-.1, .2, 0), ('LINEAR', 'EASE_IN_OUT'), fl=((0, -6, 0), 1.45))
    pose(32, (0, -1, 0), (.05, 2 * math.pi + .25, 0), lambda s: (-.2, 0, -s * 1.1), (0, -.2, 0), BACK)
    pose(39, (0, 0, 0), (0, 2 * math.pi, 0))
    clips.append(c.bake(order))

    # 6. ярость: припадает, затем вскидывает всё тело и дрожит от рёва
    pose(0, (0, 0, 0), (0, 0, 0))
    pose(10, (0, 6, -2), (.6, 0, 0), lambda s: (-.9, -s * .7, s * .5), (.5, 0, 0), BACK, fl=((0, 8, 0), .6))
    pose(17, (0, -5, 3), (-.55, 0, 0), lambda s: (-1.4, 0, -s * 1.7), (-.75, 0, 0), BACK, fl=((0, -12, 0), 1.7))
    for i, f in enumerate(range(20, 33, 3)):
        j = 1 if i % 2 else -1
        pose(f, (j * .7, -5, 3), (-.52 + j * .04, j * .08, j * .05), lambda s: (-1.45 + j * .1, 0, -s * 1.65), (-.7, j * .2, j * .1), fl=((0, -12 + j * 2, 0), 1.7))
    pose(39, (0, 0, 0), (0, 0, 0))
    clips.append(c.bake(order))
    return clips
