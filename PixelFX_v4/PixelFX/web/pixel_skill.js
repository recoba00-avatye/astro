/* PixelSkill — 스킬 노드 그래프 실행기 (웹). 고도판(pixel_skill.gd)과 같은 JSON 을 씀.
 *
 * 스킬 JSON: { name, nodes:[{id, type, x, y, ...params}], links:[{from, out, to}] }
 *   노드는 'in' 하나로 실행되고, 출력 포트(out)에 연결된 노드들을 이어서 실행.
 *
 *   const run = new SkillRunner(fx, { shake(p,t){}, damage(target, amount, kind){}, log(msg){} });
 *   run.run(skill, caster, [enemy1, enemy2]);   // caster / target = PixelChar
 *   run.update(dt);                              // 게임 루프에서
 */
(function (global) {
  'use strict';

  const WHO = [['caster', '시전자'], ['target', '대상'], ['all_targets', '대상 전체']];
  const AT = [['target', '대상'], ['caster', '시전자'], ['all_targets', '대상 전체'], ['area', '범위 중심'], ['screen', '화면 중앙']];
  const ANCHOR = [['auto', '자동(이펙트 설정)'], ['feet', '발밑'], ['center', '몸 가운데'], ['head', '머리 위']];

  // p: [key, label, kind, default, options]
  const NODE_TYPES = {
    start: { ko: '시작', color: '#ffd84a', outs: [['next', '다음']], params: [] },
    anim: {
      ko: '캐릭터 애니', color: '#7ad0ff', outs: [['start', '즉시'], ['hit', '타격 프레임'], ['end', '끝']],
      params: [['who', '누구', 'select', 'caster', WHO], ['anim', '애니', 'select', 'attack', [['attack', 'attack 공격'], ['cast', 'cast 시전'], ['guard', 'guard 방어'], ['hit', 'hit 피격'], ['idle', 'idle 대기'], ['walk', 'walk 걷기'], ['death', 'death 쓰러짐']]]],
    },
    effect: {
      ko: '이펙트', color: '#ff8a5a', outs: [['start', '즉시'], ['hit', '타격 프레임'], ['end', '끝']],
      params: [['fx', '이펙트', 'fx', 'hit'], ['variant', '색', 'variant', ''], ['at', '위치', 'select', 'target', AT],
        ['anchor', '기준', 'select', 'auto', ANCHOR], ['scale', '크기 배율', 'number', 1], ['ox', '옆 이동(px)', 'number', 0], ['oy', '위아래 이동(px)', 'number', 0],
        ['flip', '방향', 'select', 'auto', [['auto', '자동(시전자 쪽 기준)'], ['none', '그대로'], ['flip', '반전']]], ['duration', '반복 이펙트 시간(초)', 'number', 1.5]],
    },
    projectile: {
      ko: '투사체', color: '#ff5ab4', outs: [['start', '즉시'], ['fire', '쏠 때마다'], ['arrive', '도착할 때마다'], ['done', '모두 도착']],
      params: [['fx', '이펙트', 'fx', 'proj_fire'], ['variant', '색', 'variant', ''],
        ['from', '출발', 'select', 'caster', [['caster', '시전자'], ['sky', '하늘(위에서 떨어짐)']]],
        ['to', '목표', 'select', 'target', [['target', '대상'], ['all_targets', '대상 전체'], ['pierce', '관통(일직선으로 전부)'], ['area', '범위 중심']]],
        ['speed', '처음 속도(px/초)', 'number', 420], ['accel', '가속도(px/초²)', 'number', 0], ['arc', '포물선 높이(px)', 'number', 0], ['arc_rand', '포물선 랜덤(px)', 'number', 0],
        ['count', '발 수(목표마다)', 'number', 1], ['interval', '발 간격(초)', 'number', 0], ['spread', '퍼짐 각도(도)', 'number', 0], ['jitter', '탄착 흩어짐(px)', 'number', 0],
        ['shadow', '바닥 그림자', 'select', 'yes', [['yes', '있음'], ['no', '없음']]],
        ['muzzle', '발사 섬광', 'fx', ''], ['mx', '총구 앞(도트 px)', 'number', 10], ['my', '총구 위아래(도트 px)', 'number', -2],
        ['casing', '탄피', 'fx', ''], ['recoil', '반동(도트 px)', 'number', 0],
        ['impact', '착탄 이펙트', 'fx', ''], ['scale', '크기 배율', 'number', 1]],
    },
    wait: { ko: '대기', color: '#a8a2c8', outs: [['next', '다음']], params: [['time', '시간(초)', 'number', 0.3]] },
    damage: {
      ko: '피해·회복', color: '#ff3a3a', outs: [['next', '다음']],
      params: [['who', '누구', 'select', 'target', WHO], ['amount', '수치', 'number', 10],
        ['kind', '종류', 'select', 'normal', [['normal', '일반'], ['crit', '크리티컬'], ['heal', '회복'], ['dot', '도트'], ['miss', '빗나감']]]],
    },
    dot: {
      ko: '도트 (지속)', color: '#b46aff', outs: [['tick', '틱마다'], ['end', '끝']],
      params: [['who', '누구', 'select', 'target', WHO], ['status_fx', '상태 이펙트(반복)', 'fx', 'burn_status'], ['tick_fx', '틱 이펙트', 'fx', 'burn_tick'],
        ['variant', '색', 'variant', ''], ['ticks', '횟수', 'number', 3], ['interval', '간격(초)', 'number', 0.6], ['amount', '틱 수치', 'number', 4],
        ['kind', '종류', 'select', 'dot', [['dot', '피해'], ['heal', '회복']]]],
    },
    repeat: { ko: '반복', color: '#5ad8a0', outs: [['each', '매번'], ['end', '끝']], params: [['count', '횟수', 'number', 3], ['interval', '간격(초)', 'number', 0.2]] },
    dash: {
      ko: '돌진', color: '#6fdcb8', outs: [['arrive', '도착'], ['back', '복귀']],
      params: [['distance', '대상 앞 거리(px)', 'number', 40], ['time', '가는 시간(초)', 'number', 0.15], ['hold', '머무는 시간(초)', 'number', 0.35], ['fx', '출발 이펙트', 'fx', 'dash_dust']],
    },
    shake: { ko: '화면 흔들기', color: '#c8a070', outs: [['next', '다음']], params: [['power', '세기(px)', 'number', 4], ['time', '시간(초)', 'number', 0.25]] },
  };

  class SkillRunner {
    constructor(fx, hooks = {}) {
      this.fx = fx; this.hooks = hooks;
      this.timers = []; this.active = [];
      this.flipAll = false;
    }

    stop() {
      this.timers.length = 0;
      for (const a of this.active) if (a && !a.done) a.stop();
      this.active.length = 0;
    }

    after(t, fn) { this.timers.push({ t, fn }); }

    update(dt) {
      for (const tm of this.timers.slice()) {
        tm.t -= dt;
        if (tm.t <= 0) { this.timers.splice(this.timers.indexOf(tm), 1); tm.fn(); }
      }
      this.active = this.active.filter(a => a && !a.done);
    }

    run(skill, caster, targets) {
      this.skill = skill;
      this.nodes = Object.fromEntries((skill.nodes || []).map(n => [n.id, n]));
      this.links = skill.links || [];
      const ctx = { caster, targets: targets.filter(Boolean), target: targets[0] };
      for (const n of skill.nodes || []) if (n.type === 'start') this.exec(n.id, ctx);
    }

    emit(id, port, ctx) {
      for (const l of this.links) if (l.from === id && l.out === port) this.exec(l.to, ctx);
    }

    p(n, key) {
      const def = (NODE_TYPES[n.type].params.find(q => q[0] === key) || [])[3];
      return n[key] !== undefined && n[key] !== '' ? n[key] : def;
    }

    whoList(n, ctx, key = 'who') {
      const w = this.p(n, key);
      if (w === 'caster') return [ctx.caster];
      if (w === 'all_targets') return ctx.targets;
      return [ctx.target];
    }

    fxScale(ch, n) { return Math.max(1, Math.round(((ch && (ch.fxScale || ch.scale)) || 3) * (+this.p(n, 'scale') || 1))); }

    pos(ch, fxName, anchor) {
      const info = this.fx.effects[fxName] || {};
      let a = anchor && anchor !== 'auto' ? anchor : info.anchor;
      if (a === 'area' || a === 'screen' || a === 'projectile') a = (a === 'area') ? 'feet' : 'center';
      return ch.anchor(a || 'center');
    }

    areaCenter(ctx) {
      const t = ctx.targets.length ? ctx.targets : [ctx.target];
      const x = t.reduce((s, c) => s + c.anchor('feet').x, 0) / t.length;
      const y = t.reduce((s, c) => s + c.anchor('feet').y, 0) / t.length;
      return { x, y };
    }

    exec(id, ctx) {
      const n = this.nodes[id];
      if (!n || !NODE_TYPES[n.type]) return;
      const H = this.hooks, fx = this.fx;
      switch (n.type) {
        case 'start': this.emit(id, 'next', ctx); break;

        case 'anim': {
          const list = this.whoList(n, ctx);
          list.forEach((ch, i) => {
            const c2 = { ...ctx, target: n.who === 'all_targets' ? ch : ctx.target };
            const anim = this.p(n, 'anim');
            ch.play(anim, {
              onHit: () => this.emit(id, 'hit', c2),
              onEnd: () => { this.emit(id, 'end', c2); if (!ch.dead) ch.play('idle'); },
            });
          });
          this.emit(id, 'start', ctx);
          break;
        }

        case 'effect': {
          const name = this.p(n, 'fx'); const info = fx.effects[name];
          if (!info) { this.emit(id, 'start', ctx); this.emit(id, 'hit', ctx); this.emit(id, 'end', ctx); break; }
          const at = this.p(n, 'at');
          let spots;
          if (at === 'area') spots = [[this.areaCenter(ctx), ctx.target, ctx]];
          else if (at === 'screen') spots = [[H.screenCenter ? H.screenCenter() : { x: 200, y: 150 }, ctx.target, ctx]];
          else spots = this.whoList(n, ctx, 'at').map(ch => [this.pos(ch, name, this.p(n, 'anchor')), ch, { ...ctx, target: at === 'all_targets' ? ch : ctx.target }]);
          spots.forEach(([p, ch, c2]) => {
            const sc = this.fxScale(ctx.caster || ch, n);
            let flip = false;
            const mode = this.p(n, 'flip');
            if (mode === 'flip') flip = true;
            else if (mode === 'auto') flip = ctx.caster && ctx.target && ctx.caster.anchor('feet').x > ctx.target.anchor('feet').x;
            const inst = fx.play(name, p.x + (+this.p(n, 'ox')) * sc * (flip ? -1 : 1), p.y + (+this.p(n, 'oy')) * sc, {
              variant: n.variant || undefined, scale: sc, flip, z: 10,
              duration: info.loop ? +this.p(n, 'duration') : 0,
              onHit: () => this.emit(id, 'hit', c2), onEnd: () => this.emit(id, 'end', c2),
            });
            this.active.push(inst);
          });
          this.emit(id, 'start', ctx);
          break;
        }

        case 'projectile': {
          const name = this.p(n, 'fx');
          const c = ctx.caster, fs = this.fxScale(c, n);
          const to = this.p(n, 'to'), from = this.p(n, 'from');
          const count = Math.max(1, Math.round(+this.p(n, 'count'))), iv = +this.p(n, 'interval');
          const spread = (+this.p(n, 'spread')) * Math.PI / 180, jit = +this.p(n, 'jitter');
          const arc0 = +this.p(n, 'arc'), arcR = +this.p(n, 'arc_rand');
          const shadow = this.p(n, 'shadow') === 'yes';
          let aims;
          if (to === 'all_targets') aims = ctx.targets.map(t => ({ t }));
          else if (to === 'area') aims = [{ t: ctx.target, area: true }];
          else if (to === 'pierce') aims = [{ t: ctx.target, pierce: true }];
          else aims = [{ t: ctx.target }];
          const total = aims.length * count * (to === 'pierce' ? ctx.targets.length : 1);
          let arrived = 0;
          const arrive = (c2) => { this.emit(id, 'arrive', c2); if (++arrived >= total) this.emit(id, 'done', ctx); };
          const launch = (aim, i) => {
            const t = aim.t;
            let goal = aim.area ? this.areaCenter(ctx) : t.anchor(from === 'sky' ? 'feet' : 'center');
            if (aim.area && from !== 'sky') goal = { x: goal.x, y: goal.y - 4 * fs };
            const facing = Math.sign(goal.x - c.anchor('feet').x) || 1;
            const base = c.anchor('center');
            let start = { x: base.x + facing * (+this.p(n, 'mx')) * fs, y: base.y + (+this.p(n, 'my')) * fs };
            const gFeet = (aim.area ? goal.y : t.anchor('feet').y);
            let g = { x: goal.x + (Math.random() * 2 - 1) * jit, y: goal.y + (Math.random() * 2 - 1) * jit * (from === 'sky' ? 0.35 : 1) };
            if (from === 'sky') { start = { x: g.x - 70 - Math.random() * 30, y: g.y - 320 }; }
            if (count > 1 && spread > 0 && from !== 'sky') {
              const off = spread * (i / (count - 1) - 0.5), dx = g.x - start.x, dy = g.y - start.y;
              g = { x: start.x + dx * Math.cos(off) - dy * Math.sin(off), y: start.y + dx * Math.sin(off) + dy * Math.cos(off) };
            }
            let end = g;
            const passed = new Set();
            if (aim.pierce) {
              const far = ctx.targets.reduce((m, q) => Math.max(m, Math.abs(q.anchor('center').x - start.x)), 0) + 80;
              const ang = Math.atan2(g.y - start.y, g.x - start.x);
              end = { x: start.x + Math.cos(ang) * far / Math.max(0.2, Math.abs(Math.cos(ang))), y: start.y + Math.sin(ang) * far / Math.max(0.2, Math.abs(Math.cos(ang))) };
            }
            // muzzle flash, casing, recoil
            const mz = this.p(n, 'muzzle');
            const ang = Math.atan2(end.y - start.y, end.x - start.x);
            if (mz && fx.effects[mz] && from !== 'sky') fx.play(mz, start.x, start.y, { scale: fs, rotation: ang, flipV: Math.cos(ang) < 0, z: 14, variant: fx.variants(mz).includes(n.variant) ? n.variant : undefined });
            const cs = this.p(n, 'casing');
            if (cs && fx.effects[cs] && from !== 'sky') fx.casing(cs, start.x - facing * 3 * fs, start.y, { scale: fs, dir: -facing, groundY: c.anchor('feet').y + Math.random() * 4 * fs });
            const rc = +this.p(n, 'recoil');
            if (rc && from !== 'sky') { c.offsetX = -facing * rc * fs / 2; this.after(0.05, () => { c.offsetX = -facing * rc * fs / 4; }); this.after(0.11, () => { c.offsetX = 0; }); }
            this.emit(id, 'fire', { ...ctx, target: t });
            const opts = {
              variant: n.variant || undefined, scale: fs, speed: +this.p(n, 'speed'), accel: +this.p(n, 'accel'),
              arc: aim.pierce ? 0 : arc0 + (Math.random() * 2 - 1) * arcR, z: 12, shadow, shadowW: Math.min(10, (fx.effects[name] || {}).h * 0.6 || 6),
              groundFrom: from === 'sky' ? gFeet : c.anchor('feet').y, groundTo: from === 'sky' ? gFeet : (aim.pierce ? c.anchor('feet').y : gFeet),
              impact: aim.pierce ? undefined : (this.p(n, 'impact') || undefined),
            };
            if (aim.pierce) {
              opts.onMove = (p) => {
                for (const q of ctx.targets) {
                  if (passed.has(q)) continue;
                  if ((p.x - q.anchor('center').x) * Math.sign(end.x - start.x) >= 0) {
                    passed.add(q);
                    const imp = this.p(n, 'impact');
                    if (imp && fx.effects[imp]) { const qp = q.anchor('center'); fx.play(imp, qp.x, qp.y, { scale: fs, variant: n.variant || undefined, z: 13 }); }
                    arrive({ ...ctx, target: q });
                  }
                }
              };
              opts.onArrive = () => { for (const q of ctx.targets) if (!passed.has(q)) { passed.add(q); arrive({ ...ctx, target: q }); } };
            } else opts.onArrive = () => arrive({ ...ctx, target: t });
            const inst = fx.shoot(name, start, end, opts);
            if (inst) this.active.push(inst);
          };
          for (let i = 0; i < count; i++) {
            const fire = () => aims.forEach(aim => launch(aim, i));
            if (iv > 0 && i > 0) this.after(i * iv, fire); else fire();
          }
          this.emit(id, 'start', ctx);
          break;
        }

        case 'wait': this.after(+this.p(n, 'time'), () => this.emit(id, 'next', ctx)); break;

        case 'damage': {
          for (const ch of this.whoList(n, ctx)) {
            const kind = this.p(n, 'kind');
            if (H.damage) H.damage(ch, +this.p(n, 'amount'), kind);
            if (kind !== 'heal' && kind !== 'miss') ch.hurt();
          }
          this.emit(id, 'next', ctx);
          break;
        }

        case 'dot': {
          const list = this.whoList(n, ctx);
          const ticks = Math.max(1, +this.p(n, 'ticks')), iv = +this.p(n, 'interval');
          for (const ch of list) {
            const c2 = { ...ctx, target: ch };
            const st = this.p(n, 'status_fx');
            if (st && fx.effects[st]) {
              const p = this.pos(ch, st, 'auto');
              this.active.push(fx.play(st, p.x, p.y, { variant: n.variant || undefined, scale: this.fxScale(ch, n), loop: true, duration: ticks * iv + 0.1, z: 8 }));
            }
            for (let i = 1; i <= ticks; i++) {
              this.after(i * iv, () => {
                const tf = this.p(n, 'tick_fx');
                if (tf && fx.effects[tf]) {
                  const p = this.pos(ch, tf, 'center');
                  fx.play(tf, p.x, p.y, { variant: n.variant || undefined, scale: this.fxScale(ch, n), z: 11 });
                }
                const heal = this.p(n, 'kind') === 'heal';
                if (H.damage) H.damage(ch, +this.p(n, 'amount'), heal ? 'heal' : 'dot');
                if (!heal) ch.flash = 0.08;
                this.emit(id, 'tick', c2);
                if (i === ticks) this.emit(id, 'end', c2);
              });
            }
          }
          break;
        }

        case 'repeat': {
          const cnt = Math.max(1, +this.p(n, 'count')), iv = +this.p(n, 'interval');
          for (let i = 0; i < cnt; i++) this.after(i * iv, () => { this.emit(id, 'each', ctx); if (i === cnt - 1) this.emit(id, 'end', ctx); });
          break;
        }

        case 'dash': {
          const c = ctx.caster, t = ctx.target;
          const sx = c.anchor('feet').x, tx = t.anchor('feet').x;
          const dir = Math.sign(tx - sx) || 1;
          const goal = tx - dir * (+this.p(n, 'distance')) - sx;
          const T = Math.max(0.01, +this.p(n, 'time')), hold = +this.p(n, 'hold');
          const f0 = this.p(n, 'fx');
          if (f0 && fx.effects[f0]) { const p = c.anchor('feet'); fx.play(f0, p.x, p.y, { scale: c.fxScale || c.scale, flip: dir < 0, z: 5 }); }
          const anim = { t: 0 };
          const tick = () => {
            anim.t += 1 / 60;
            const k = Math.min(1, anim.t / T);
            c.offsetX = goal * (1 - (1 - k) ** 2);
            if (k < 1) this.after(1 / 60, tick);
            else {
              this.emit(id, 'arrive', ctx);
              this.after(hold, () => {
                const back = { t: 0 };
                const tb = () => {
                  back.t += 1 / 60;
                  const kb = Math.min(1, back.t / (T * 1.4));
                  c.offsetX = goal * (1 - kb);
                  if (kb < 1) this.after(1 / 60, tb); else { c.offsetX = 0; this.emit(id, 'back', ctx); }
                };
                tb();
              });
            }
          };
          tick();
          break;
        }

        case 'shake': if (H.shake) H.shake(+this.p(n, 'power'), +this.p(n, 'time')); this.emit(id, 'next', ctx); break;
      }
    }
  }

  global.SkillRunner = SkillRunner;
  global.SKILL_NODE_TYPES = NODE_TYPES;
  if (typeof module !== 'undefined') module.exports = { SkillRunner, NODE_TYPES };
})(typeof window !== 'undefined' ? window : globalThis);
