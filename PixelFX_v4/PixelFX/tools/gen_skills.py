"""Example skill graphs -> lab/skills/*.json (same format the web lab exports)."""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "lab", "skills")


class G:
    def __init__(self, name, desc, group="기본", kind=""):
        self.d = {"name": name, "desc": desc, "group": group, "kind": kind, "nodes": [], "links": []}
        self.n = 0

    def node(self, type_, col, row, **p):
        self.n += 1
        nid = f"n{self.n}"
        self.d["nodes"].append({"id": nid, "type": type_, "x": 30 + col * 210, "y": 30 + row * 120, **p})
        return nid

    def link(self, a, out, b):
        self.d["links"].append({"from": a, "out": out, "to": b})


def fireball():
    g = G("화염구", "시전 → 마법진 → 불덩이 발사 → 폭발 → 화상 3틱")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    mc = g.node("effect", 2, 1, fx="magic_circle", variant="fire", at="caster")
    p = g.node("projectile", 2, 0, fx="proj_fire", variant="fire", to="target", speed=460)
    e = g.node("effect", 3, 0, fx="explosion_small", variant="fire", at="target", anchor="center")
    d = g.node("damage", 4, 0, who="target", amount=24, kind="normal")
    dt = g.node("dot", 5, 0, who="target", status_fx="burn_status", tick_fx="burn_tick", variant="fire", ticks=3, interval=0.6, amount=5)
    g.link(s, "next", a); g.link(a, "start", mc); g.link(a, "hit", p); g.link(p, "arrive", e); g.link(e, "start", d); g.link(d, "next", dt)
    return g.d


def combo():
    g = G("3연 베기", "돌진 → 공격 애니 타격 프레임에서 3번 베기 → 크리티컬 마무리 + 흔들기")
    s = g.node("start", 0, 0)
    ds = g.node("dash", 1, 0, distance=44, time=0.14, hold=1.3)
    a = g.node("anim", 2, 0, who="caster", anim="attack")
    r = g.node("repeat", 3, 0, count=3, interval=0.17)
    sl = g.node("effect", 4, 0, fx="slash", variant="steel", at="target", anchor="center")
    d = g.node("damage", 5, 0, who="target", amount=8)
    w = g.node("wait", 4, 1, time=0.2)
    cr = g.node("effect", 5, 1, fx="slash_x", variant="blood", at="target", anchor="center")
    d2 = g.node("damage", 6, 1, who="target", amount=32, kind="crit")
    sh = g.node("shake", 7, 1, power=5, time=0.25)
    g.link(s, "next", ds); g.link(ds, "arrive", a); g.link(a, "hit", r); g.link(r, "each", sl); g.link(sl, "hit", d)
    g.link(r, "end", w); g.link(w, "next", cr); g.link(cr, "hit", d2); g.link(d2, "next", sh)
    return g.d


def meteor():
    g = G("메테오", "마법진 채널링 → 경고 원 → 메테오 샤워 → 전체 피해 + 흔들기")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    mc = g.node("effect", 2, 1, fx="magic_circle_loop", variant="fire", at="caster", duration=1.8)
    wc = g.node("effect", 2, 0, fx="warning_circle", variant="blood", at="area", duration=0.9)
    w = g.node("wait", 3, 0, time=0.6)
    m = g.node("effect", 4, 0, fx="meteor_shower", variant="fire", at="area")
    d = g.node("damage", 5, 0, who="all_targets", amount=30)
    sh = g.node("shake", 6, 0, power=6, time=0.5)
    g.link(s, "next", a); g.link(a, "start", mc); g.link(a, "hit", wc); g.link(wc, "start", w); g.link(w, "next", m); g.link(m, "hit", d); g.link(d, "next", sh)
    return g.d


def chain():
    g = G("연쇄 번개", "대상 전체에 낙뢰 → 피해 → 감전 2틱")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    l = g.node("effect", 2, 0, fx="lightning_strike", variant="electric", at="all_targets")
    d = g.node("damage", 3, 0, who="target", amount=18)
    dt = g.node("dot", 4, 0, who="target", status_fx="shock_status", tick_fx="shock_tick", variant="electric", ticks=2, interval=0.5, amount=4)
    g.link(s, "next", a); g.link(a, "hit", l); g.link(l, "hit", d); g.link(d, "next", dt)
    return g.d


def poison_arrow():
    g = G("독화살", "화살 발사 → 꽂힘 → 피해 → 중독 4틱")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="attack")
    p = g.node("projectile", 2, 0, fx="proj_arrow", variant="poison", to="target", speed=620, arc=24)
    h = g.node("effect", 3, 0, fx="arrow_hit", variant="poison", at="target", anchor="center")
    d = g.node("damage", 4, 0, who="target", amount=12)
    dt = g.node("dot", 5, 0, who="target", status_fx="poison_status", tick_fx="poison_tick", variant="poison", ticks=4, interval=0.5, amount=3)
    g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", h); g.link(h, "start", d); g.link(d, "next", dt)
    return g.d


def heal():
    g = G("치유", "시전 섬광 → 회복 → 재생 3틱")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    cf = g.node("effect", 2, 1, fx="cast_flash", variant="holy", at="caster", anchor="center")
    h = g.node("effect", 2, 0, fx="heal", variant="heal", at="caster")
    d = g.node("damage", 3, 0, who="caster", amount=30, kind="heal")
    dt = g.node("dot", 4, 0, who="caster", status_fx="regen", tick_fx="heal_tick", variant="heal", ticks=3, interval=0.6, amount=6, kind="heal")
    g.link(s, "next", a); g.link(a, "start", cf); g.link(a, "hit", h); g.link(h, "hit", d); g.link(d, "next", dt)
    return g.d


def frost():
    g = G("빙결 폭발", "서리 폭발(범위) → 전체 피해 → 대상 전체 빙결")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    n = g.node("effect", 2, 0, fx="frost_nova", variant="ice", at="area")
    d = g.node("damage", 3, 0, who="all_targets", amount=15)
    fz = g.node("effect", 4, 0, fx="freeze", variant="ice", at="all_targets")
    g.link(s, "next", a); g.link(a, "hit", n); g.link(n, "hit", d); g.link(d, "next", fz)
    return g.d


def bite():
    g = G("흡혈", "돌진 → 물기 → 피해 → 영혼 흡수 → 시전자 회복")
    s = g.node("start", 0, 0)
    ds = g.node("dash", 1, 0, distance=36, time=0.12, hold=0.5)
    a = g.node("anim", 2, 0, who="caster", anim="attack")
    b = g.node("effect", 3, 0, fx="bite", variant="blood", at="target", anchor="center")
    d = g.node("damage", 4, 0, who="target", amount=18)
    w = g.node("wait", 2, 1, time=0.2)
    sd = g.node("effect", 3, 1, fx="heal_tick", variant="heal", at="caster", anchor="center")
    d2 = g.node("damage", 4, 1, who="caster", amount=9, kind="heal")
    g.link(s, "next", ds); g.link(ds, "arrive", a); g.link(a, "hit", b); g.link(b, "hit", d); g.link(ds, "back", w); g.link(w, "next", sd); g.link(sd, "start", d2)
    return g.d


def power():
    g = G("각성", "기 모으기 → 오라 + 공격력 증가")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    c = g.node("effect", 2, 0, fx="cast_charge", variant="fire", at="caster", anchor="center")
    p = g.node("effect", 3, 0, fx="power_up", variant="gold", at="caster", duration=2.4)
    u = g.node("effect", 3, 1, fx="atk_up", variant="blood", at="caster")
    sh = g.node("shake", 4, 0, power=3, time=0.2)
    g.link(s, "next", a); g.link(a, "start", c); g.link(c, "hit", p); g.link(c, "hit", u); g.link(p, "start", sh)
    return g.d


def black_hole():
    g = G("블랙홀", "블랙홀이 빨아들이다 대폭발 → 전체 크리티컬")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    bh = g.node("effect", 2, 0, fx="black_hole", variant="dark", at="area", anchor="center", oy=-6, duration=1.6)
    t = g.node("dot", 3, 1, who="all_targets", status_fx="", tick_fx="", ticks=3, interval=0.45, amount=3)
    ex = g.node("effect", 3, 0, fx="big_explosion", variant="dark", at="area")
    d = g.node("damage", 4, 0, who="all_targets", amount=45, kind="crit")
    sh = g.node("shake", 5, 0, power=7, time=0.5)
    g.link(s, "next", a); g.link(a, "hit", bh); g.link(bh, "start", t); g.link(bh, "end", ex); g.link(ex, "hit", d); g.link(d, "next", sh)
    return g.d


def judgment():
    g = G("심판", "마법진 → 범위에 빛기둥 → 전체 피해")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="cast")
    mc = g.node("effect", 2, 1, fx="magic_circle", variant="holy", at="caster")
    j = g.node("effect", 2, 0, fx="holy_judgment", variant="holy", at="area")
    d = g.node("damage", 3, 0, who="all_targets", amount=26)
    sh = g.node("shake", 4, 0, power=4, time=0.3)
    g.link(s, "next", a); g.link(a, "start", mc); g.link(a, "hit", j); g.link(j, "hit", d); g.link(d, "next", sh)
    return g.d


def guard():
    g = G("방패 막기", "방어 애니 → 타격 프레임에 패링 섬광 → 보호막 2초")
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim="guard")
    p = g.node("effect", 2, 0, fx="parry", variant="gold", at="caster", anchor="center", ox=8)
    b = g.node("effect", 3, 0, fx="shield_bubble", variant="holy", at="caster", duration=2.0)
    u = g.node("effect", 3, 1, fx="def_up", variant="gold", at="caster")
    g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "start", b); g.link(p, "start", u)
    return g.d


SKILLS = {"guard": guard, "fireball": fireball, "combo_slash": combo, "meteor": meteor, "chain_lightning": chain, "poison_arrow": poison_arrow,
          "heal": heal, "frost_nova": frost, "vampire_bite": bite, "power_up": power, "black_hole": black_hole, "judgment": judgment}

# ======================================================================== ranged series
ARROW = dict(muzzle="bow_release", mx=8, my=-2, speed=380, accel=1400, arc=14, shadow="yes")
GUN = dict(mx=12, my=-2, speed=900, accel=1800, arc=0, shadow="yes")


def _chain(g, items, links_from=None):
    """items: list of (type, col, row, params, (from_id, out)) ; returns ids"""


def arrow_skill(name, desc, kind, build):
    g = G(name, desc, "활", kind)
    build(g)
    return g.d


def gun_skill(name, desc, kind, build):
    g = G(name, desc, "총", kind)
    build(g)
    return g.d


def A(**kw):
    d = dict(ARROW); d.update(kw); return d


def Gp(**kw):
    d = dict(GUN); d.update(kw); return d


def basic_hit(g, src, out, col, row, fx, variant, amount, kind="normal", at="target"):
    e = g.node("effect", col, row, fx=fx, variant=variant, at=at, anchor="center")
    d = g.node("damage", col + 1, row, who="target" if at != "all_targets" else "all_targets", amount=amount, kind=kind)
    g.link(src, out, e); g.link(e, "start", d)
    return e, d


def bow_start(g, anim="attack"):
    s = g.node("start", 0, 0)
    a = g.node("anim", 1, 0, who="caster", anim=anim)
    g.link(s, "next", a)
    return a


RANGED = {}


def reg(key):
    def deco(fn):
        RANGED[key] = fn
        return fn
    return deco


# ---------------- 활 · 단일
@reg("bow_basic")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_plain", variant="steel", **A())
        g.link(a, "hit", p)
        basic_hit(g, p, "arrive", 3, 0, "arrow_impact", "steel", 12)
    return arrow_skill("기본 사격", "시위를 놓아 화살 한 발. 가속하며 날아가고 바닥에 그림자.", "단일", b)


@reg("bow_power")
def _():
    def b(g):
        a = bow_start(g, "cast")
        ch = g.node("effect", 2, 0, fx="bow_charge", variant="holy", at="caster", anchor="center", ox=8)
        p = g.node("projectile", 3, 0, fx="arrow_plain", variant="gold", **A(speed=600, accel=2800, arc=0))
        e, d = basic_hit(g, p, "arrive", 4, 0, "sniper_impact", "holy", 30, "crit")
        sh = g.node("shake", 6, 0, power=3, time=0.2)
        g.link(a, "start", ch); g.link(ch, "hit", p); g.link(d, "next", sh)
    return arrow_skill("강사", "활시위에 빛을 모았다가 한 번에 꿰뚫는 강한 한 발.", "단일", b)


@reg("bow_triple")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_plain", variant="steel", **A(count=3, interval=0.14, arc=10))
        g.link(a, "hit", p)
        basic_hit(g, p, "arrive", 3, 0, "arrow_impact", "steel", 7)
    return arrow_skill("3연사", "같은 대상에게 빠르게 세 발.", "단일", b)


@reg("bow_fire")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_elem", variant="fire", **A(muzzle="bow_release", speed=360))
        e, d = basic_hit(g, p, "arrive", 3, 0, "fire_burst", "fire", 14)
        dt = g.node("dot", 5, 0, who="target", status_fx="burn_status", tick_fx="burn_tick", variant="fire", ticks=3, interval=0.6, amount=4)
        g.link(a, "hit", p); g.link(d, "next", dt)
    return arrow_skill("화염 화살", "불붙은 화살 → 화염 폭발 → 화상 3틱.", "단일", b)


@reg("bow_ice")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_elem", variant="ice", **A())
        e, d = basic_hit(g, p, "arrive", 3, 0, "ice_burst", "ice", 12)
        fz = g.node("effect", 5, 0, fx="freeze", variant="ice", at="target")
        g.link(a, "hit", p); g.link(d, "next", fz)
    return arrow_skill("빙결 화살", "얼음 화살 → 얼음 파편 → 대상 빙결.", "단일", b)


@reg("bow_poison")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_elem", variant="poison", **A(arc=20))
        e, d = basic_hit(g, p, "arrive", 3, 0, "arrow_impact", "poison", 9)
        dt = g.node("dot", 5, 0, who="target", status_fx="poison_status", tick_fx="poison_tick", variant="poison", ticks=4, interval=0.5, amount=3)
        g.link(a, "hit", p); g.link(d, "next", dt)
    return arrow_skill("맹독 화살", "독이 흐르는 화살 → 중독 4틱.", "단일", b)


@reg("bow_thunder")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_elem", variant="electric", **A(speed=480, accel=2200, arc=6))
        e, d = basic_hit(g, p, "arrive", 3, 0, "zap", "electric", 13)
        dt = g.node("dot", 5, 0, who="target", status_fx="shock_status", tick_fx="shock_tick", variant="electric", ticks=2, interval=0.5, amount=4)
        g.link(a, "hit", p); g.link(d, "next", dt)
    return arrow_skill("뇌전 화살", "번개를 두른 화살 → 감전 2틱.", "단일", b)


@reg("bow_snipe")
def _():
    def b(g):
        s = g.node("start", 0, 0)
        tm = g.node("effect", 1, 0, fx="target_mark", variant="blood", at="target", duration=1.1)
        w = g.node("wait", 2, 0, time=0.85)
        a = g.node("anim", 3, 0, who="caster", anim="attack")
        p = g.node("projectile", 4, 0, fx="arrow_plain", variant="gold", **A(speed=700, accel=3200, arc=0))
        e, d = basic_hit(g, p, "arrive", 5, 0, "sniper_impact", "steel", 40, "crit")
        sh = g.node("shake", 7, 0, power=4, time=0.25)
        g.link(s, "next", tm); g.link(tm, "start", w); g.link(w, "next", a); g.link(a, "hit", p); g.link(d, "next", sh)
    return arrow_skill("저격 화살", "조준 표시로 겨누고 → 아주 빠른 한 발 → 크리티컬.", "단일", b)


@reg("bow_crossbow")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_bolt", variant="steel", **A(speed=650, accel=1500, arc=4))
        e, d = basic_hit(g, p, "arrive", 3, 0, "arrow_impact", "steel", 18)
        sp = g.node("effect", 3, 1, fx="bullet_spark", variant="steel", at="target", anchor="center")
        g.link(a, "hit", p); g.link(p, "arrive", sp)
    return arrow_skill("석궁 볼트", "짧고 굵은 볼트가 거의 일직선으로 꽂힘.", "단일", b)


@reg("bow_bomb")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_bomb", variant="steel", **A(arc=34, speed=320, accel=600))
        e, d = basic_hit(g, p, "arrive", 3, 0, "explosion_small", "fire", 20)
        sh = g.node("shake", 5, 0, power=3, time=0.2)
        g.link(a, "hit", p); g.link(d, "next", sh)
    return arrow_skill("폭발 화살", "폭탄을 단 화살이 포물선으로 → 꽝.", "단일", b)


# ---------------- 활 · 광역
@reg("bow_spread")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_plain", variant="steel", **A(to="all_targets", count=3, spread=14, arc=10))
        g.link(a, "hit", p)
        basic_hit(g, p, "arrive", 3, 0, "arrow_impact", "steel", 7)
    return arrow_skill("확산 사격", "대상마다 부채꼴로 세 발씩.", "광역", b)


def _rain(g, fx, variant, impact, amount, warn_variant="blood", count=6, after=None):
    a = bow_start(g, "cast")
    wc = g.node("effect", 2, 1, fx="warning_circle", variant=warn_variant, at="area", duration=1.4)
    up = g.node("projectile", 2, 0, fx="arrow_plain", variant="steel", **A(arc=120, speed=520, accel=0, count=3, interval=0.06, jitter=20))
    p = g.node("projectile", 3, 0, fx=fx, variant=variant, from_="sky", **A(muzzle="", to="all_targets", count=count, interval=0.07, jitter=26, speed=220, accel=2600, arc=0, impact=impact))
    p_d = g.d["nodes"][-1]; p_d["from"] = "sky"; p_d.pop("from_", None)
    d = g.node("damage", 4, 0, who="target", amount=amount)
    g.link(a, "start", wc); g.link(a, "hit", up); g.link(up, "done", p); g.link(p, "arrive", d)
    return p


@reg("bow_rain")
def _():
    def b(g):
        _rain(g, "arrow_plain", "steel", "arrow_stuck", 4)
    return arrow_skill("화살비", "하늘로 쏘아 올린 화살이 범위에 쏟아짐. 떨어질수록 그림자가 커짐.", "광역", b)


@reg("bow_fire_rain")
def _():
    def b(g):
        p = _rain(g, "arrow_elem", "fire", "ignite", 4, count=5)
        sc = g.node("effect", 4, 1, fx="scorch", variant="fire", at="area", duration=2.0)
        dt = g.node("dot", 5, 1, who="all_targets", status_fx="burn_status", tick_fx="burn_tick", variant="fire", ticks=3, interval=0.6, amount=3)
        g.link(p, "done", sc); g.link(sc, "start", dt)
    return arrow_skill("불화살비", "불화살이 쏟아지고 바닥이 불탐 → 전체 화상.", "광역", b)


@reg("bow_pierce")
def _():
    def b(g):
        a = bow_start(g)
        pl = g.node("effect", 2, 1, fx="pierce_line", variant="wind", at="caster", anchor="center", ox=8, oy=-2)
        p = g.node("projectile", 2, 0, fx="arrow_plain", variant="steel", **A(to="pierce", speed=520, accel=2400, arc=0, impact="arrow_impact"))
        d = g.node("damage", 3, 0, who="target", amount=16)
        g.link(a, "hit", p); g.link(p, "fire", pl); g.link(p, "arrive", d)
    return arrow_skill("관통 사격", "일직선의 모든 대상을 꿰뚫는 한 발 + 관통 궤적.", "광역", b)


@reg("bow_spirit")
def _():
    def b(g):
        a = bow_start(g, "cast")
        p = g.node("projectile", 2, 0, fx="arrow_spirit", variant="arcane", **A(muzzle="bow_release", to="all_targets", count=2, interval=0.2, arc=40, arc_rand=40, speed=300, accel=900))
        g.link(a, "hit", p)
        basic_hit(g, p, "arrive", 3, 0, "laser_hit", "arcane", 9)
    return arrow_skill("정령 유도 화살", "휘어 날아가는 빛의 화살이 대상마다 두 발씩.", "광역", b)


@reg("bow_storm")
def _():
    def b(g):
        a = bow_start(g)
        p = g.node("projectile", 2, 0, fx="arrow_plain", variant="steel", **A(to="all_targets", count=10, interval=0.06, jitter=10, arc=8, speed=520, accel=1800))
        g.link(a, "hit", p)
        basic_hit(g, p, "arrive", 3, 0, "arrow_impact", "steel", 3)
    return arrow_skill("폭풍 연사", "눈 깜짝할 새 대상 전체에 열 발씩.", "광역", b)


@reg("bow_ice_rain")
def _():
    def b(g):
        p = _rain(g, "arrow_elem", "ice", "frostbite_tick", 3, warn_variant="arcane")
        fn = g.node("effect", 4, 1, fx="frost_nova", variant="ice", at="area")
        d = g.node("damage", 5, 1, who="all_targets", amount=10)
        g.link(p, "done", fn); g.link(fn, "hit", d)
    return arrow_skill("빙결 화살비", "얼음 화살비 → 마지막에 서리 폭발.", "광역", b)


@reg("bow_thunder_rain")
def _():
    def b(g):
        p = _rain(g, "arrow_elem", "electric", "zap", 3, warn_variant="gold")
        ls = g.node("effect", 4, 1, fx="lightning_strike", variant="electric", at="all_targets")
        d = g.node("damage", 5, 1, who="target", amount=12)
        dt = g.node("dot", 6, 1, who="target", status_fx="shock_status", tick_fx="shock_tick", variant="electric", ticks=2, interval=0.5, amount=3)
        g.link(p, "done", ls); g.link(ls, "hit", d); g.link(d, "next", dt)
    return arrow_skill("뇌전 화살비", "번개 화살비 → 대상마다 낙뢰 → 감전.", "광역", b)


@reg("bow_ballista")
def _():
    def b(g):
        a = bow_start(g, "cast")
        ch = g.node("effect", 2, 0, fx="bow_charge", variant="steel", at="caster", anchor="center", ox=8)
        p = g.node("projectile", 3, 0, fx="arrow_ballista", variant="steel", **A(to="pierce", speed=260, accel=2600, arc=0, impact="sniper_impact", muzzle="bow_release"))
        pl = g.node("effect", 3, 1, fx="pierce_line", variant="steel", at="caster", anchor="center", ox=8)
        d = g.node("damage", 4, 0, who="target", amount=28, kind="crit")
        sh = g.node("shake", 5, 0, power=5, time=0.3)
        g.link(a, "start", ch); g.link(ch, "hit", p); g.link(p, "fire", pl); g.link(p, "arrive", d); g.link(d, "next", sh)
    return arrow_skill("발리스타", "창만 한 볼트가 일직선을 전부 꿰뚫음.", "광역", b)


@reg("bow_heaven")
def _():
    def b(g):
        s = g.node("start", 0, 0)
        a = g.node("anim", 1, 0, who="caster", anim="cast")
        mc = g.node("effect", 2, 2, fx="magic_circle", variant="holy", at="caster")
        wc = g.node("effect", 2, 1, fx="warning_circle", variant="gold", at="area", duration=1.6)
        p = g.node("projectile", 2, 0, fx="arrow_spirit", variant="holy", **A(muzzle="", to="all_targets", count=8, interval=0.05, jitter=30, speed=220, accel=2800, arc=0, impact="arrow_impact"))
        p_d = g.d["nodes"][-1]; p_d["from"] = "sky"
        d = g.node("damage", 3, 0, who="target", amount=3)
        j = g.node("effect", 3, 1, fx="holy_judgment", variant="holy", at="area")
        d2 = g.node("damage", 4, 1, who="all_targets", amount=25, kind="crit")
        sh = g.node("shake", 5, 1, power=5, time=0.4)
        g.link(s, "next", a); g.link(a, "start", mc); g.link(a, "start", wc); g.link(a, "hit", p); g.link(p, "arrive", d)
        g.link(p, "done", j); g.link(j, "hit", d2); g.link(d2, "next", sh)
    return arrow_skill("천공의 화살비", "빛의 화살이 하늘을 메운 뒤 심판의 빛기둥으로 마무리.", "광역", b)


# ---------------- 총 · 단일
def gun_start(g, anim="attack"):
    return bow_start(g, anim)


def smoke_after(g, src, col, row):
    sm = g.node("effect", col, row, fx="muzzle_smoke", variant="smoke", at="caster", anchor="center", ox=12, oy=-2)
    g.link(src, "fire", sm)


@reg("gun_pistol")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="bullet", variant="fire", **Gp(muzzle="muzzle_small", casing="casing_pistol", recoil=2))
        g.link(a, "hit", p); smoke_after(g, p, 3, 1)
        basic_hit(g, p, "arrive", 3, 0, "bullet_spark", "fire", 10)
    return gun_skill("권총 단발", "탕! 총구 섬광 → 탄피가 튀어 바닥에 통통 → 착탄 불꽃.", "단일", b)


@reg("gun_double")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="bullet", variant="fire", **Gp(muzzle="muzzle_small", casing="casing_pistol", recoil=2, count=2, interval=0.15))
        g.link(a, "hit", p); smoke_after(g, p, 3, 1)
        basic_hit(g, p, "arrive", 3, 0, "bullet_spark", "fire", 8)
    return gun_skill("더블 탭", "같은 대상에 빠르게 두 발.", "단일", b)


@reg("gun_burst")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="bullet_tracer", variant="fire", **Gp(muzzle="muzzle_big", casing="casing_rifle", recoil=2, count=3, interval=0.09, speed=1100, accel=2000, jitter=4))
        g.link(a, "hit", p); smoke_after(g, p, 3, 1)
        basic_hit(g, p, "arrive", 3, 0, "bullet_spark", "fire", 8)
    return gun_skill("3점사", "소총 3발 점사, 예광탄 꼬리 + 긴 탄피.", "단일", b)


@reg("gun_sniper")
def _():
    def b(g):
        s = g.node("start", 0, 0)
        tm = g.node("effect", 1, 0, fx="target_mark", variant="blood", at="target", duration=1.2)
        w = g.node("wait", 2, 0, time=0.9)
        a = g.node("anim", 3, 0, who="caster", anim="attack")
        p = g.node("projectile", 4, 0, fx="bullet_heavy", variant="steel", **Gp(muzzle="muzzle_big", casing="casing_rifle", recoil=6, speed=1400, accel=3000))
        pl = g.node("effect", 4, 1, fx="pierce_line", variant="steel", at="caster", anchor="center", ox=12, oy=-2)
        e, d = basic_hit(g, p, "arrive", 5, 0, "sniper_impact", "steel", 45, "crit")
        sh = g.node("shake", 7, 0, power=5, time=0.3)
        g.link(s, "next", tm); g.link(tm, "start", w); g.link(w, "next", a); g.link(a, "hit", p); g.link(p, "fire", pl); g.link(d, "next", sh)
        smoke_after(g, p, 5, 1)
    return gun_skill("저격", "조준 → 대구경탄이 공기를 찢으며 → 크리티컬.", "단일", b)


@reg("gun_shotgun")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="pellet", variant="fire", **Gp(muzzle="muzzle_big", casing="casing_shell", recoil=7, count=7, spread=16, jitter=6, speed=700, accel=400, shadow="no"))
        g.link(a, "hit", p); smoke_after(g, p, 3, 1)
        basic_hit(g, p, "arrive", 3, 0, "bullet_spark", "fire", 3)
    return gun_skill("샷건", "산탄 일곱 알이 부채꼴로, 큰 반동과 빨간 탄피.", "단일", b)


@reg("gun_magnum")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="bullet_heavy", variant="fire", **Gp(muzzle="muzzle_big", casing="casing_pistol", recoil=8, speed=1000, accel=2400))
        e, d = basic_hit(g, p, "arrive", 3, 0, "sniper_impact", "fire", 30)
        sh = g.node("shake", 5, 0, power=3, time=0.2)
        g.link(a, "hit", p); g.link(d, "next", sh); smoke_after(g, p, 3, 1)
    return gun_skill("매그넘", "묵직한 한 발 + 큰 반동 + 강한 착탄.", "단일", b)


@reg("gun_laser")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="energy_bolt", variant="electric", **Gp(muzzle="muzzle_laser", count=3, interval=0.12, speed=800, accel=1200))
        g.link(a, "hit", p)
        basic_hit(g, p, "arrive", 3, 0, "laser_hit", "electric", 8)
    return gun_skill("레이저 블래스터", "에너지 고리 섬광 + 레이저탄 3발 (탄피 없음).", "단일", b)


@reg("gun_plasma")
def _():
    def b(g):
        a = gun_start(g, "cast")
        ch = g.node("effect", 2, 0, fx="cast_charge", variant="arcane", at="caster", anchor="center", ox=12)
        p = g.node("projectile", 3, 0, fx="plasma_ball", variant="arcane", **Gp(muzzle="muzzle_laser", recoil=6, speed=140, accel=900))
        e, d = basic_hit(g, p, "arrive", 4, 0, "arcane_burst", "arcane", 28)
        sh = g.node("shake", 6, 0, power=4, time=0.25)
        g.link(a, "start", ch); g.link(ch, "hit", p); g.link(d, "next", sh)
    return gun_skill("플라즈마 캐논", "총구에 에너지를 모았다가 → 점점 빨라지는 플라즈마탄.", "단일", b)


@reg("gun_incendiary")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="bullet_tracer", variant="fire", **Gp(muzzle="muzzle_small", casing="casing_rifle", recoil=2))
        e, d = basic_hit(g, p, "arrive", 3, 0, "ignite", "fire", 10)
        dt = g.node("dot", 5, 0, who="target", status_fx="burn_status", tick_fx="burn_tick", variant="fire", ticks=3, interval=0.6, amount=4)
        g.link(a, "hit", p); g.link(d, "next", dt); smoke_after(g, p, 3, 1)
    return gun_skill("소이탄", "맞으면 불이 붙는 탄 → 화상 3틱.", "단일", b)


@reg("gun_taser")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="energy_bolt", variant="electric", **Gp(muzzle="muzzle_laser"))
        e, d = basic_hit(g, p, "arrive", 3, 0, "zap", "electric", 10)
        dt = g.node("dot", 5, 0, who="target", status_fx="shock_status", tick_fx="shock_tick", variant="electric", ticks=3, interval=0.4, amount=3)
        g.link(a, "hit", p); g.link(d, "next", dt)
    return gun_skill("전격탄", "전기 탄 → 감전 3틱.", "단일", b)


# ---------------- 총 · 광역
@reg("gun_mg")
def _():
    def b(g):
        a = gun_start(g)
        mg = g.node("effect", 2, 1, fx="muzzle_mg", variant="fire", at="caster", anchor="center", ox=12, oy=-2, duration=1.0)
        p = g.node("projectile", 2, 0, fx="bullet_tracer", variant="fire", **Gp(to="all_targets", count=8, interval=0.11, jitter=10, casing="casing_rifle", recoil=2, speed=1000))
        g.link(a, "hit", mg); g.link(a, "hit", p)
        basic_hit(g, p, "arrive", 3, 0, "bullet_spark", "fire", 3)
    return gun_skill("기관총 난사", "총구 화염이 계속 번쩍이며 대상 전체에 연사, 탄피가 우수수.", "광역", b)


@reg("gun_shotgun_wide")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="pellet", variant="fire", **Gp(to="all_targets", muzzle="muzzle_big", casing="casing_shell", recoil=7, count=5, spread=10, jitter=8, speed=700, accel=300, shadow="no"))
        g.link(a, "hit", p); smoke_after(g, p, 3, 1)
        basic_hit(g, p, "arrive", 3, 0, "bullet_spark", "fire", 3)
    return gun_skill("광역 산탄", "대상 전체에 산탄이 흩뿌려짐.", "광역", b)


@reg("gun_grenade")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="grenade", variant="smoke", **Gp(to="area", muzzle="muzzle_small", casing="casing_shell", recoil=4, speed=300, accel=0, arc=80))
        e = g.node("effect", 3, 0, fx="explosion", variant="fire", at="area")
        d = g.node("damage", 4, 0, who="all_targets", amount=22)
        sh = g.node("shake", 5, 0, power=5, time=0.3)
        g.link(a, "hit", p); g.link(p, "arrive", e); g.link(e, "hit", d); g.link(d, "next", sh); smoke_after(g, p, 3, 1)
    return gun_skill("유탄 발사", "통! 유탄이 포물선으로 → 범위 폭발.", "광역", b)


@reg("gun_rocket")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="rocket", variant="steel", **Gp(to="area", muzzle="muzzle_big", recoil=8, speed=60, accel=2600, arc=10))
        e = g.node("effect", 3, 0, fx="big_explosion", variant="fire", at="area")
        d = g.node("damage", 4, 0, who="all_targets", amount=35)
        sh = g.node("shake", 5, 0, power=7, time=0.5)
        g.link(a, "hit", p); g.link(p, "arrive", e); g.link(e, "hit", d); g.link(d, "next", sh); smoke_after(g, p, 3, 1)
    return gun_skill("로켓 발사", "느리게 나가다 확 가속하는 로켓 → 대폭발.", "광역", b)


@reg("gun_rocket_barrage")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="rocket", variant="steel", **Gp(to="all_targets", muzzle="muzzle_small", count=2, interval=0.18, recoil=3, speed=50, accel=2400, arc=40, arc_rand=50))
        e, d = basic_hit(g, p, "arrive", 3, 0, "explosion_small", "fire", 10)
        sh = g.node("shake", 5, 0, power=2, time=0.15)
        g.link(a, "hit", p); g.link(d, "next", sh)
    return gun_skill("다연장 로켓", "로켓이 제각각 휘어 날아가 대상마다 터짐.", "광역", b)


@reg("gun_flamethrower")
def _():
    def b(g):
        a = gun_start(g)
        fb = g.node("effect", 2, 0, fx="fire_breath", variant="fire", at="caster", anchor="center", ox=10, scale=2)
        d = g.node("damage", 3, 0, who="all_targets", amount=12)
        dt = g.node("dot", 4, 0, who="all_targets", status_fx="burn_status", tick_fx="burn_tick", variant="fire", ticks=3, interval=0.6, amount=4)
        g.link(a, "hit", fb); g.link(fb, "hit", d); g.link(d, "next", dt)
    return gun_skill("화염 방사", "앞을 불길로 쓸어버림 → 전체 화상.", "광역", b)


@reg("gun_airstrike")
def _():
    def b(g):
        s = g.node("start", 0, 0)
        a = g.node("anim", 1, 0, who="caster", anim="cast")
        wc = g.node("effect", 2, 0, fx="warning_circle", variant="blood", at="area", duration=1.0)
        w = g.node("wait", 3, 0, time=0.7)
        p = g.node("projectile", 4, 0, fx="proj_bomb", variant="smoke", **Gp(to="all_targets", count=2, interval=0.25, jitter=20, speed=90, accel=1700, mx=0, my=0))
        p_d = g.d["nodes"][-1]; p_d["from"] = "sky"
        e, d = basic_hit(g, p, "arrive", 5, 0, "explosion", "fire", 12)
        sh = g.node("shake", 7, 0, power=3, time=0.2)
        g.link(s, "next", a); g.link(a, "start", wc); g.link(wc, "start", w); g.link(w, "next", p); g.link(d, "next", sh)
    return gun_skill("공습", "경고 원 → 하늘에서 폭탄이 떨어짐 (그림자가 점점 커짐) → 폭발.", "광역", b)


@reg("gun_railgun")
def _():
    def b(g):
        a = gun_start(g, "cast")
        ch = g.node("effect", 2, 0, fx="cast_charge", variant="electric", at="caster", anchor="center", ox=12)
        bm = g.node("effect", 3, 0, fx="beam_shot", variant="electric", at="caster", anchor="center", ox=12, oy=-2)
        hit = g.node("effect", 4, 0, fx="laser_hit", variant="electric", at="all_targets", anchor="center")
        d = g.node("damage", 5, 0, who="all_targets", amount=30)
        sh = g.node("shake", 6, 0, power=4, time=0.3)
        g.link(a, "start", ch); g.link(ch, "hit", bm); g.link(bm, "hit", hit); g.link(bm, "hit", d); g.link(d, "next", sh)
    return gun_skill("레일건", "에너지를 모아 일직선 빔으로 전부 관통.", "광역", b)


@reg("gun_flashbang")
def _():
    def b(g):
        a = gun_start(g)
        p = g.node("projectile", 2, 0, fx="grenade", variant="steel", **Gp(to="area", muzzle="", speed=280, accel=0, arc=70))
        fl = g.node("effect", 3, 0, fx="holy_star", variant="holy", at="area", anchor="center", scale=2, oy=-10)
        st = g.node("effect", 4, 1, fx="stun", variant="gold", at="all_targets", anchor="head", duration=2.0)
        d = g.node("damage", 4, 0, who="all_targets", amount=5)
        g.link(a, "hit", p); g.link(p, "arrive", fl); g.link(fl, "start", d); g.link(fl, "start", st)
    return gun_skill("섬광탄", "던진 섬광탄이 번쩍 → 전체 기절.", "광역", b)


@reg("gun_minigun")
def _():
    def b(g):
        a = gun_start(g)
        mg = g.node("effect", 2, 1, fx="muzzle_mg", variant="fire", at="caster", anchor="center", ox=12, oy=-2, duration=2.1)
        p = g.node("projectile", 2, 0, fx="bullet_tracer", variant="fire", **Gp(to="all_targets", count=20, interval=0.1, jitter=14, casing="casing_rifle", recoil=3, speed=1100))
        d = g.node("damage", 4, 0, who="target", amount=2)
        sp = g.node("effect", 3, 0, fx="bullet_spark", variant="fire", at="target", anchor="center")
        sh = g.node("shake", 3, 1, power=4, time=0.3)
        g.link(a, "hit", mg); g.link(a, "hit", p); g.link(p, "arrive", sp); g.link(sp, "start", d); g.link(p, "done", sh)
    return gun_skill("미니건", "2초 동안 쏟아지는 탄막과 탄피 비 → 마무리 흔들기.", "광역", b)


# ======================================================================== weapon series (v4)
WEAPON = {}


def wreg(key):
    def deco(fn):
        WEAPON[key] = fn
        return fn
    return deco


def W(group, name, desc, kind, build):
    g = G(name, desc, group, kind)
    build(g)
    return g.d


def dash_anim(g, dist=60, hold=0.55, anim="attack", col=1):
    s = g.node("start", 0, 0)
    ds = g.node("dash", col, 0, distance=dist, time=0.13, hold=hold)
    a = g.node("anim", col + 1, 0, who="caster", anim=anim)
    g.link(s, "next", ds); g.link(ds, "arrive", a)
    return a


def fx(g, col, row, name, at="target", anchor="auto", **kw):
    return g.node("effect", col, row, fx=name, at=at, anchor=anchor, **kw)


def dmg(g, col, row, amount, who="target", kind="normal"):
    return g.node("damage", col, row, who=who, amount=amount, kind=kind)


# ---------------- 창
@wreg("w_spear_thrust")
def _():
    def b(g):
        a = dash_anim(g, 70)
        e = fx(g, 3, 0, "spear_thrust", at="caster", anchor="center", ox=6)
        i = fx(g, 4, 0, "spear_impact", anchor="center"); d = dmg(g, 5, 0, 14)
        g.link(a, "hit", e); g.link(e, "hit", i); g.link(e, "hit", d)
    return W("창", "창 찌르기", "다가가 길게 찌름 + 창끝 불꽃.", "단일", b)


@wreg("w_spear_triple")
def _():
    def b(g):
        a = dash_anim(g, 70)
        e = fx(g, 3, 0, "spear_triple", at="caster", anchor="center", ox=6)
        r = g.node("repeat", 4, 0, count=3, interval=0.09)
        i = fx(g, 5, 0, "spear_impact", anchor="center"); d = dmg(g, 5, 1, 6)
        g.link(a, "hit", e); g.link(e, "hit", r); g.link(r, "each", i); g.link(r, "each", d)
    return W("창", "3연 찌르기", "높이를 바꿔 세 번 찌름 → 3타.", "단일", b)


@wreg("w_spear_dive")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        e = fx(g, 2, 0, "spear_dive", anchor="feet"); d = dmg(g, 3, 0, 26, kind="crit"); sh = g.node("shake", 4, 0, power=5, time=0.3)
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", d); g.link(d, "next", sh)
    return W("창", "도약 내려찍기", "하늘에서 창을 꽂아 땅이 갈라짐 → 크리티컬.", "단일", b)


@wreg("w_spear_spin")
def _():
    def b(g):
        a = dash_anim(g, 50)
        e = fx(g, 3, 0, "spear_spin", at="caster", anchor="center"); d = dmg(g, 4, 0, 10, who="all_targets")
        i = fx(g, 4, 1, "spear_impact", at="all_targets", anchor="center")
        g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", i)
    return W("창", "회전창", "창을 한 바퀴 돌려 주변 전체를 벰.", "광역", b)


@wreg("w_spear_pierce")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        e = fx(g, 2, 0, "spear_pierce_line", at="caster", anchor="center", ox=6)
        i = fx(g, 3, 1, "spear_impact", at="all_targets", anchor="center"); d = dmg(g, 3, 0, 16, who="all_targets")
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", i)
    return W("창", "관통 섬광", "일직선 섬광으로 전부 꿰뚫음.", "광역", b)


@wreg("w_spear_rain")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        wc = fx(g, 2, 1, "warning_circle", at="area", variant="blood", duration=1.0); w = g.node("wait", 2, 0, time=0.5)
        e = fx(g, 3, 0, "spear_rain", at="area"); d = dmg(g, 4, 0, 12, who="all_targets"); sh = g.node("shake", 5, 0, power=3, time=0.25)
        g.link(s, "next", a); g.link(a, "start", wc); g.link(a, "start", w); g.link(w, "next", e); g.link(e, "hit", d); g.link(d, "next", sh)
    return W("창", "창비", "경고 원 → 하늘에서 창이 쏟아짐.", "광역", b)


# ---------------- 도끼·둔기
@wreg("w_axe_chop")
def _():
    def b(g):
        a = dash_anim(g, 55)
        e = fx(g, 3, 0, "axe_chop", anchor="center"); i = fx(g, 4, 1, "heavy_impact", anchor="center"); d = dmg(g, 4, 0, 18)
        sh = g.node("shake", 5, 0, power=3, time=0.2)
        g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", i); g.link(d, "next", sh)
    return W("도끼·둔기", "도끼 내려찍기", "묵직한 도끼질 + 짓눌리는 타격.", "단일", b)


@wreg("w_hammer_stun")
def _():
    def b(g):
        a = dash_anim(g, 55)
        e = fx(g, 3, 0, "hammer_smash", anchor="feet"); d = dmg(g, 4, 0, 16)
        st = fx(g, 4, 1, "stun", anchor="head", variant="gold", duration=1.6); sh = g.node("shake", 5, 0, power=4, time=0.25)
        g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", st); g.link(d, "next", sh)
    return W("도끼·둔기", "기절 강타", "망치로 내려쳐 기절시킴.", "단일", b)


@wreg("w_axe_execute")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        tm = fx(g, 2, 1, "target_mark", variant="blood", duration=0.9); w = g.node("wait", 2, 0, time=0.6)
        e = fx(g, 3, 0, "axe_execute", anchor="feet"); d = dmg(g, 4, 0, 40, kind="crit"); sh = g.node("shake", 5, 0, power=6, time=0.35)
        g.link(s, "next", a); g.link(a, "start", tm); g.link(a, "start", w); g.link(w, "next", e); g.link(e, "hit", d); g.link(d, "next", sh)
    return W("도끼·둔기", "처형", "조준 → 거대한 칼날이 떨어짐 → 크리티컬.", "단일", b)


@wreg("w_axe_whirlwind")
def _():
    def b(g):
        a = dash_anim(g, 40, hold=1.3)
        e = fx(g, 3, 0, "axe_whirlwind", at="caster", anchor="feet", duration=1.2)
        r = g.node("repeat", 3, 1, count=4, interval=0.28); d = dmg(g, 4, 1, 4, who="all_targets")
        g.link(a, "start", e); g.link(a, "start", r); g.link(r, "each", d)
    return W("도끼·둔기", "회오리 도끼", "빙글빙글 돌며 주변 전체 4타.", "광역", b)


@wreg("w_hammer_quake")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        e = fx(g, 2, 0, "hammer_quake", at="caster", anchor="feet", ox=24); d = dmg(g, 3, 0, 14, who="all_targets")
        sw = fx(g, 3, 1, "shockwave_line", at="caster", anchor="feet", ox=10); sh = g.node("shake", 4, 0, power=7, time=0.45)
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", sw); g.link(d, "next", sh)
    return W("도끼·둔기", "대지 강타", "땅을 내려쳐 앞으로 충격파가 달림.", "광역", b)


@wreg("w_axe_throw")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        p = g.node("projectile", 2, 0, fx="axe_throw", to="all_targets", speed=280, accel=500, arc=18, shadow="yes", impact="heavy_impact", mx=8, my=-4)
        d = dmg(g, 3, 0, 10)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("도끼·둔기", "투척 도끼", "빙글 도는 도끼를 대상마다 던짐.", "광역", b)


# ---------------- 단검
@wreg("w_dagger_combo")
def _():
    def b(g):
        a = dash_anim(g, 45, hold=0.7)
        r = g.node("repeat", 3, 0, count=3, interval=0.12)
        e = fx(g, 4, 0, "dagger_x", anchor="center"); d = dmg(g, 4, 1, 5)
        g.link(a, "start", r); g.link(r, "each", e); g.link(r, "each", d)
    return W("단검", "쌍검 연격", "X자 베기를 세 번 연달아.", "단일", b)


@wreg("w_backstab")
def _():
    def b(g):
        s = g.node("start", 0, 0)
        sm = fx(g, 1, 1, "smoke_bomb", at="caster", anchor="feet", variant="smoke")
        ds = g.node("dash", 1, 0, distance=26, time=0.08, hold=0.6)
        e = fx(g, 2, 0, "backstab", anchor="center"); d = dmg(g, 3, 0, 26, kind="crit")
        g.link(s, "next", sm); g.link(s, "next", ds); g.link(ds, "arrive", e); g.link(e, "hit", d)
    return W("단검", "기습", "연막 → 순식간에 붙어 치명타.", "단일", b)


@wreg("w_poison_stab")
def _():
    def b(g):
        a = dash_anim(g, 50)
        e = fx(g, 3, 0, "poison_blade", anchor="center"); d = dmg(g, 4, 0, 8)
        dt = g.node("dot", 5, 0, who="target", status_fx="poison_status", tick_fx="poison_tick", variant="poison", ticks=4, interval=0.5, amount=3)
        g.link(a, "hit", e); g.link(e, "hit", d); g.link(d, "next", dt)
    return W("단검", "독 찌르기", "독 칼날로 베고 → 중독 4틱.", "단일", b)


@wreg("w_dagger_fan")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        f = fx(g, 2, 1, "fan_of_knives", at="caster", anchor="center", ox=6)
        p = g.node("projectile", 2, 0, fx="dagger_spin", to="all_targets", count=2, interval=0.1, speed=420, accel=900, arc=6, impact="dagger_impact", mx=8)
        d = dmg(g, 3, 0, 6)
        g.link(s, "next", a); g.link(a, "hit", f); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("단검", "부채 칼날", "칼날을 부채꼴로 뿌려 대상마다 두 발.", "광역", b)


@wreg("w_dagger_dance")
def _():
    def b(g):
        a = dash_anim(g, 40, hold=0.9)
        r = g.node("repeat", 3, 0, count=2, interval=0.35)
        e = fx(g, 4, 0, "dagger_dance", at="all_targets", anchor="center"); d = dmg(g, 4, 1, 7, who="all_targets")
        g.link(a, "start", r); g.link(r, "each", e); g.link(e, "hit", d)
    return W("단검", "칼춤", "대상 전체에 번개 같은 베기 두 번.", "광역", b)


@wreg("w_shadow_assault")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        sm = fx(g, 2, 0, "smoke_bomb", at="area", anchor="feet", variant="dark")
        w = g.node("wait", 3, 0, time=0.35)
        e = fx(g, 4, 0, "crit_slash", at="all_targets", anchor="center", variant="dark"); d = dmg(g, 5, 0, 12, who="all_targets", kind="crit")
        g.link(s, "next", a); g.link(a, "start", sm); g.link(sm, "start", w); g.link(w, "next", e); g.link(e, "hit", d)
    return W("단검", "그림자 난무", "연막 속에서 대상 전체에 치명 일격.", "광역", b)


# ---------------- 격투
@wreg("w_punch_combo")
def _():
    def b(g):
        a = dash_anim(g, 40, hold=0.9)
        r = g.node("repeat", 3, 0, count=4, interval=0.11)
        j = fx(g, 4, 0, "jab", anchor="center"); d = dmg(g, 4, 1, 3)
        fin = fx(g, 5, 0, "straight", at="caster", anchor="center", ox=6); d2 = dmg(g, 6, 0, 10); sh = g.node("shake", 7, 0, power=3, time=0.2)
        g.link(a, "start", r); g.link(r, "each", j); g.link(r, "each", d); g.link(r, "end", fin); g.link(fin, "hit", d2); g.link(d2, "next", sh)
    return W("격투", "연타 + 정권", "잽 네 번 → 마무리 정권.", "단일", b)


@wreg("w_uppercut")
def _():
    def b(g):
        a = dash_anim(g, 40)
        e = fx(g, 3, 0, "uppercut", anchor="center"); d = dmg(g, 4, 0, 14); k = fx(g, 4, 1, "knockup", anchor="feet")
        g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", k)
    return W("격투", "어퍼컷", "올려쳐서 띄움.", "단일", b)


@wreg("w_ki_blast")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        p = g.node("projectile", 2, 0, fx="ki_blast", variant="holy", speed=240, accel=900, impact="staff_impact", shadow="yes", mx=8)
        d = dmg(g, 3, 0, 14)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("격투", "기공탄", "손바닥에서 기의 구슬 발사.", "단일", b)


@wreg("w_ki_wave")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        ch = fx(g, 2, 1, "ki_charge", at="caster", anchor="feet", variant="holy", duration=0.9); w = g.node("wait", 2, 0, time=0.9)
        a2 = g.node("anim", 3, 0, who="caster", anim="attack")
        e = fx(g, 4, 0, "ki_wave", at="caster", anchor="center", ox=6, variant="holy"); d = dmg(g, 5, 0, 18, who="all_targets"); sh = g.node("shake", 6, 0, power=5, time=0.3)
        g.link(s, "next", a); g.link(a, "start", ch); g.link(a, "start", w); g.link(w, "next", a2); g.link(a2, "hit", e); g.link(e, "hit", d); g.link(d, "next", sh)
    return W("격투", "장풍", "기를 모았다가 굵은 파동으로 전부 날림.", "광역", b)


@wreg("w_ground_pound")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        e = fx(g, 2, 0, "ground_pound", at="caster", anchor="feet", ox=12); d = dmg(g, 3, 0, 12, who="all_targets")
        k = fx(g, 3, 1, "knockup", at="all_targets", anchor="feet"); sh = g.node("shake", 4, 0, power=5, time=0.3)
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", k); g.link(d, "next", sh)
    return W("격투", "지면 내려치기", "땅을 쾅 → 주변 전체 띄우기.", "광역", b)


@wreg("w_hundred_fists")
def _():
    def b(g):
        a = dash_anim(g, 45, hold=1.0)
        e = fx(g, 3, 0, "hundred_fists", at="caster", anchor="center", ox=4)
        r = g.node("repeat", 4, 0, count=6, interval=0.1); d = dmg(g, 5, 0, 2, who="all_targets")
        g.link(a, "start", e); g.link(a, "start", r); g.link(r, "each", d)
    return W("격투", "백열권", "주먹 잔상이 쏟아지며 앞쪽 전체 6타.", "광역", b)


# ---------------- 지팡이
@wreg("w_wand_bolt")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        p = g.node("projectile", 2, 0, fx="wand_bolt", speed=260, accel=1100, impact="staff_impact", shadow="yes", mx=8)
        d = dmg(g, 3, 0, 10)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("지팡이", "마력탄", "가속하는 작은 마력 구슬.", "단일", b)


@wreg("w_magic_missile")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        p = g.node("projectile", 2, 0, fx="magic_missile", count=3, interval=0.12, speed=220, accel=900, arc=24, arc_rand=30, impact="staff_impact", mx=8)
        d = dmg(g, 3, 0, 5)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("지팡이", "매직 미사일", "휘어 날아가는 마력 화살 세 발.", "단일", b)


@wreg("w_staff_beam")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        ch = fx(g, 2, 1, "staff_charge", at="caster", anchor="feet", duration=0.8); w = g.node("wait", 2, 0, time=0.8)
        e = fx(g, 3, 0, "staff_beam", at="caster", anchor="center", ox=6); d = dmg(g, 4, 0, 22)
        g.link(s, "next", a); g.link(a, "start", ch); g.link(a, "start", w); g.link(w, "next", e); g.link(e, "hit", d)
    return W("지팡이", "지팡이 광선", "충전 → 마력 광선.", "단일", b)


@wreg("w_arcane_barrage")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        p = g.node("projectile", 2, 0, fx="wand_bolt", to="all_targets", count=3, interval=0.08, speed=240, accel=1000, arc=20, arc_rand=40, impact="staff_impact", mx=8)
        d = dmg(g, 3, 0, 4)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("지팡이", "마력 연사", "대상마다 휘어 나는 마력탄 세 발.", "광역", b)


@wreg("w_star_drop")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        e = fx(g, 2, 0, "star_drop", at="all_targets", anchor="feet"); d = dmg(g, 3, 0, 12)
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", d)
    return W("지팡이", "별 낙하", "대상마다 별이 하나씩 떨어짐.", "광역", b)


@wreg("w_staff_nova")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        e = fx(g, 2, 0, "staff_slam", at="caster", anchor="feet", ox=8); n = fx(g, 3, 1, "staff_nova", at="area", anchor="feet", scale=2)
        d = dmg(g, 3, 0, 10, who="all_targets")
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", n); g.link(e, "hit", d)
    return W("지팡이", "마력 파동", "지팡이로 찍어 범위 전체에 파동.", "광역", b)


# ---------------- 낫·채찍
@wreg("w_scythe_reap")
def _():
    def b(g):
        a = dash_anim(g, 60)
        e = fx(g, 3, 0, "scythe_reap", anchor="center"); i = fx(g, 4, 1, "scythe_impact", anchor="center"); d = dmg(g, 4, 0, 16)
        g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", i)
    return W("낫·채찍", "낫 베기", "크게 휘어진 낫으로 벰.", "단일", b)


@wreg("w_whip_lash")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        e = fx(g, 2, 0, "whip_lash", at="caster", anchor="center", ox=6); c = fx(g, 3, 1, "whip_crack", anchor="center"); d = dmg(g, 3, 0, 12)
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", d); g.link(e, "hit", c)
    return W("낫·채찍", "채찍질", "멀리서 채찍 → 끝에서 딱.", "단일", b)


@wreg("w_death_scythe")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        m = fx(g, 2, 1, "reaper_mark", anchor="head", duration=1.1); w = g.node("wait", 2, 0, time=0.9)
        e = fx(g, 3, 0, "death_scythe", anchor="center"); d = dmg(g, 4, 0, 40, kind="crit"); sh = g.node("shake", 5, 0, power=5, time=0.3)
        g.link(s, "next", a); g.link(a, "start", m); g.link(a, "start", w); g.link(w, "next", e); g.link(e, "hit", d); g.link(d, "next", sh)
    return W("낫·채찍", "사신의 낫", "사신 표식 → 거대한 낫 → 크리티컬.", "단일", b)


@wreg("w_scythe_spin")
def _():
    def b(g):
        a = dash_anim(g, 45)
        e = fx(g, 3, 0, "scythe_spin", at="caster", anchor="center"); d = dmg(g, 4, 0, 12, who="all_targets")
        g.link(a, "hit", e); g.link(e, "hit", d)
    return W("낫·채찍", "낫 회전", "낫을 한 바퀴 돌려 주변 전체.", "광역", b)


@wreg("w_whip_flurry")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        e = fx(g, 2, 0, "whip_flurry", at="caster", anchor="center", ox=6)
        r = g.node("repeat", 3, 0, count=3, interval=0.12); d = dmg(g, 4, 0, 4, who="all_targets")
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", r); g.link(r, "each", d)
    return W("낫·채찍", "채찍 난타", "채찍 네 줄기가 앞쪽 전체를 3번 후려침.", "광역", b)


@wreg("w_soul_harvest")
def _():
    def b(g):
        a = dash_anim(g, 50)
        e = fx(g, 3, 0, "scythe_harvest", at="caster", anchor="center", ox=10); d = dmg(g, 4, 0, 12, who="all_targets")
        sr = fx(g, 4, 1, "soul_reap", at="caster", anchor="center"); h = dmg(g, 5, 1, 10, who="caster", kind="heal")
        g.link(a, "hit", e); g.link(e, "hit", d); g.link(d, "next", sr); g.link(sr, "end", h)
    return W("낫·채찍", "영혼 수확", "넓게 베고 → 영혼을 거둬 체력 회복.", "광역", b)


# ---------------- 투척
@wreg("w_shuriken")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        p = g.node("projectile", 2, 0, fx="shuriken", count=3, interval=0.1, speed=420, accel=700, jitter=6, impact="throw_impact", mx=8)
        d = dmg(g, 3, 0, 4)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("투척", "수리검 3연투", "수리검 세 개를 연달아.", "단일", b)


@wreg("w_boomerang")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        p = g.node("projectile", 2, 0, fx="boomerang", variant="earth", speed=330, accel=0, arc=34, impact="throw_impact", mx=8)
        d = dmg(g, 3, 0, 9); r = g.node("wait", 4, 0, time=0.2); d2 = dmg(g, 5, 0, 6)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d); g.link(d, "next", r); g.link(r, "next", d2)
    return W("투척", "부메랑", "휘어 날아가 두 번 맞힘.", "단일", b)


@wreg("w_bomb")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        p = g.node("projectile", 2, 0, fx="bomb_throw", variant="smoke", speed=250, accel=0, arc=60, impact="bomb_blast", mx=8, my=-6)
        d = dmg(g, 3, 0, 20); sh = g.node("shake", 4, 0, power=4, time=0.25)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d); g.link(d, "next", sh)
    return W("투척", "폭탄 투척", "포물선 폭탄 → 꽝.", "단일", b)


@wreg("w_shuriken_rain")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="cast")
        e = fx(g, 2, 0, "shuriken_rain", at="area"); d = dmg(g, 3, 0, 10, who="all_targets")
        g.link(s, "next", a); g.link(a, "hit", e); g.link(e, "hit", d)
    return W("투척", "수리검 비", "범위에 수리검이 우수수.", "광역", b)


@wreg("w_molotov")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        p = g.node("projectile", 2, 0, fx="molotov", to="area", speed=250, accel=0, arc=60, mx=8, my=-6)
        e = fx(g, 3, 0, "molotov_burst", at="area", anchor="feet", scale=2); d = dmg(g, 4, 0, 8, who="all_targets")
        dt = g.node("dot", 5, 0, who="all_targets", status_fx="burn_status", tick_fx="burn_tick", variant="fire", ticks=3, interval=0.6, amount=3)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", e); g.link(e, "hit", d); g.link(d, "next", dt)
    return W("투척", "화염병", "깨진 자리에 불길 → 전체 화상.", "광역", b)


@wreg("w_chakram")
def _():
    def b(g):
        s = g.node("start", 0, 0); a = g.node("anim", 1, 0, who="caster", anim="attack")
        p = g.node("projectile", 2, 0, fx="chakram", to="pierce", speed=360, accel=300, impact="throw_impact", mx=8)
        d = dmg(g, 3, 0, 11)
        g.link(s, "next", a); g.link(a, "hit", p); g.link(p, "arrive", d)
    return W("투척", "차크람 관통", "일직선의 대상을 전부 베며 지나감.", "광역", b)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k, fn in SKILLS.items():
        json.dump(fn(), open(os.path.join(OUT, k + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, fn in RANGED.items():
        json.dump(fn(), open(os.path.join(OUT, k + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, fn in WEAPON.items():
        json.dump(fn(), open(os.path.join(OUT, k + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(SKILLS) + len(RANGED) + len(WEAPON), "skills (ranged", len(RANGED), ", weapons", len(WEAPON), ")")
