/* PixelFX web player — 도트 이펙트 시트를 Canvas 2D 로 재생
 *
 *   const fx = new PixelFX({ base: 'pixel_fx/' });   // manifest.json 과 sheets/ 가 있는 폴더
 *   await fx.load();
 *   fx.play('slash', x, y, { variant: 'fire', scale: 3, rotation: 0.5, flip: true, onHit() {...} });
 *   fx.shoot('proj_fire', {x:40,y:600}, {x:300,y:200}, { speed: 420, impact: 'explosion_small', onArrive(p) {...} });
 *   fx.update(dt);  fx.draw(ctx);   // 게임 루프에서 (dt = 초)
 *
 * 옵션: variant, scale(기본 3), rotation, flip, flipV, speed(재생 배율), loop, duration(반복 이펙트 자동 끄기, 초),
 *       alpha, z(그리기 순서), onHit(), onEnd()
 * shoot 옵션: speed(처음 속도 px/초), accel(가속도 px/초², 0 = 등속), arc(포물선 높이), shadow(true = 바닥 그림자),
 *       groundFrom/groundTo(그림자 바닥 y, 출발·도착), shadowW(그림자 폭, 도트 px), impact, onMove(inst, k), onArrive()
 * fx.casing('casing_pistol', x, y, { dir: -1, scale: 3, groundY, variant })  — 튀어나와 통통 튀는 탄피
 * play() 가 돌려주는 객체: .stop(), .x/.y 를 바꾸면 따라 움직임, .done
 */
(function (global) {
  'use strict';

  class PixelFX {
    constructor(opts = {}) {
      this.base = opts.base || '';
      this.defaultScale = opts.scale || 3;
      this.effects = {};
      this.images = {};      // url or atlas name -> Image
      this.list = [];
      this.casings = [];
      this.updating = false;
      this.sortDirty = false;
    }

    async load(manifestUrl) {
      const res = await fetch(manifestUrl || this.base + 'manifest.json');
      this.useManifest(await res.json());
      return this;
    }

    /** sources: { "slash_fire": "data:..."  또는  { atlas: "attack", x: 0, y: 128 } }, atlases: { attack: "data:..." } */
    useManifest(m, sources, atlases) {
      this.manifest = m;
      this.effects = m.effects;
      this.sources = sources || null;
      this.atlases = atlases || null;
      return this;
    }

    has(name) { return !!this.effects[name]; }
    variants(name) { return (this.effects[name] || {}).variants || []; }

    _image(url) {
      let img = this.images[url];
      if (!img) { img = new Image(); img.src = url; this.images[url] = img; }
      return img;
    }

    /** -> { img, ox, oy } */
    src(name, variant) {
      const key = name + '_' + variant;
      const s = this.sources && this.sources[key];
      if (s && typeof s === 'object') return { img: this._image(this.atlases[s.atlas]), ox: s.x, oy: s.y };
      return { img: this._image(s || (this.base + 'sheets/' + key + '.png')), ox: 0, oy: 0 };
    }

    preload(names) {
      const ps = [];
      for (const n of names || Object.keys(this.effects))
        for (const v of this.variants(n)) {
          const { img } = this.src(n, v);
          ps.push(img.complete ? Promise.resolve() : new Promise(r => { img.addEventListener('load', r); img.addEventListener('error', r); }));
        }
      return Promise.all(ps);
    }

    play(name, x, y, o = {}) {
      const info = this.effects[name];
      if (!info) { console.warn('PixelFX: 없는 이펙트', name); return null; }
      let variant = o.variant || info.default;
      if (!info.variants.includes(variant)) variant = info.default;
      const inst = {
        name, variant, info, x, y, src: this.src(name, variant),
        scale: o.scale || this.defaultScale, rotation: o.rotation || 0,
        flip: !!o.flip, flipV: !!o.flipV, speed: o.speed || 1,
        loop: o.loop !== undefined ? o.loop : info.loop,
        life: o.duration || 0, alpha: o.alpha !== undefined ? o.alpha : 1, z: o.z || 0,
        t: 0, age: 0, frame: 0, done: false, hitSent: false,
        onHit: o.onHit, onEnd: o.onEnd,
        stop: () => this._end(inst),
      };
      if (info.hit === 0) this._hit(inst);
      this.list.push(inst);
      if (!this.updating) this.list.sort((a, b) => a.z - b.z);
      else this.sortDirty = true;
      return inst;
    }

    shoot(name, from, to, o = {}) {
      const dx = to.x - from.x, dy = to.y - from.y;
      const dist = Math.max(1, Math.hypot(dx, dy));
      const v0 = Math.max(1, o.speed || 360), a = o.accel || 0;
      const dur = o.duration || (a > 0 ? (-v0 + Math.sqrt(v0 * v0 + 2 * a * dist)) / a : dist / v0);
      const inst = this.play(name, from.x, from.y, Object.assign({}, o, { loop: true, duration: 0, rotation: Math.atan2(dy, dx) }));
      if (!inst) return null;
      inst.autoFlipV = true;
      inst.fly = { from, to, dur, e: 0, dist, v0, a, arc: o.arc || 0, opts: o, k: 0,
        gFrom: o.groundFrom !== undefined ? o.groundFrom : from.y, gTo: o.groundTo !== undefined ? o.groundTo : to.y };
      if (o.shadow) inst.shadow = { w: o.shadowW || 6 };
      return inst;
    }

    casing(name, x, y, o = {}) {
      const info = this.effects[name]; if (!info) return null;
      const s = o.scale || this.defaultScale, dir = o.dir || -1;
      const c = { info, src: this.src(name, o.variant || info.default), x, y, s, groundY: o.groundY !== undefined ? o.groundY : y + 20 * s,
        vx: dir * (14 + Math.random() * 22) * s, vy: -(38 + Math.random() * 22) * s, g: 300 * s, t: 0, bounce: 0, rest: 0, alpha: 1 };
      this.casings.push(c);
      return c;
    }

    _hit(p) { if (!p.hitSent) { p.hitSent = true; if (p.onHit) p.onHit(p); } }
    _end(p) {
      if (p.done) return;
      if (p.info.hit >= 0) this._hit(p);
      p.done = true;
      if (p.onEnd) p.onEnd(p);
    }

    update(dt) {
      this.updating = true;
      const activeCount = this.list.length;
      for (let i = 0; i < activeCount; i++) {
        const p = this.list[i];
        if (p.done) continue;
        const info = p.info;
        p.t += dt * p.speed; p.age += dt;
        let f = Math.floor(p.t * info.fps);
        if (f >= info.frames) {
          if (p.loop) f %= info.frames;
          else { p.frame = info.frames - 1; this._end(p); continue; }
        }
        p.frame = f;
        if (!p.hitSent && info.hit > 0 && f >= info.hit) this._hit(p);
        if (p.life > 0 && p.age >= p.life && !p.fly) { this._end(p); continue; }
        if (p.fly) {
          const F = p.fly;
          F.e += dt;
          const k = F.a > 0 && !F.opts.duration ? Math.min(1, (F.v0 * F.e + 0.5 * F.a * F.e * F.e) / F.dist) : Math.min(1, F.e / Math.max(0.01, F.dur));
          F.k = k;
          const nx = F.from.x + (F.to.x - F.from.x) * k;
          const ny = F.from.y + (F.to.y - F.from.y) * k - F.arc * 4 * k * (1 - k);
          if ((nx - p.x) ** 2 + (ny - p.y) ** 2 > 0.01) p.rotation = Math.atan2(ny - p.y, nx - p.x);
          p.x = nx; p.y = ny;
          if (F.opts.onMove) F.opts.onMove(p, k);
          if (k >= 1) {
            const o = F.opts;
            if (o.impact) {
              const iv = o.impactVariant || (this.variants(o.impact).includes(p.variant) ? p.variant : undefined);
              this.play(o.impact, F.to.x, F.to.y, { variant: iv, scale: o.impactScale || p.scale });
            }
            if (o.onArrive) o.onArrive(F.to, p);
            this._end(p);
          }
        }
      }
      let keep = 0;
      for (let i = 0; i < this.list.length; i++) if (!this.list[i].done) this.list[keep++] = this.list[i];
      this.list.length = keep;
      this.updating = false;
      if (this.sortDirty) { this.list.sort((a, b) => a.z - b.z); this.sortDirty = false; }
      for (const c of this.casings) {
        c.t += dt;
        if (c.rest > 0) { c.rest += dt; if (c.rest > 1.4) c.alpha = Math.max(0, 1 - (c.rest - 1.4) / 0.5); continue; }
        c.vy += c.g * dt; c.x += c.vx * dt; c.y += c.vy * dt;
        if (c.y >= c.groundY && c.vy > 0) {
          c.y = c.groundY; c.bounce++;
          if (c.bounce >= 3 || Math.abs(c.vy) < 30 * c.s) { c.rest = 0.0001; c.vx = 0; c.vy = 0; }
          else { c.vy = -c.vy * 0.38; c.vx *= 0.55; }
        }
      }
      this.casings = this.casings.filter(c => c.alpha > 0);
    }

    draw(ctx) {
      const smooth = ctx.imageSmoothingEnabled;
      ctx.imageSmoothingEnabled = false;
      // ground shadows first (under everything)
      for (const p of this.list) {
        if (!p.shadow || !p.fly) continue;
        const F = p.fly, gy = F.gFrom + (F.gTo - F.gFrom) * F.k;
        const hgt = Math.max(0, gy - p.y);
        const k = Math.max(0.35, Math.min(1, 1 - hgt / 260));
        const w = Math.max(3, Math.round(p.shadow.w * p.scale * k / 2)), hh = Math.max(1, Math.round(p.scale * 0.7 * k));
        const sx = Math.round(p.x - Math.cos(p.rotation || 0) * w * 0.8);   // under the body, not the tip
        ctx.fillStyle = `rgba(0,0,0,${(0.3 + 0.3 * k).toFixed(2)})`;
        for (let dy = -hh; dy <= hh; dy++) {
          const half = Math.round(w * Math.sqrt(Math.max(0, 1 - (dy / (hh + 0.5)) ** 2)));
          ctx.fillRect(sx - half, Math.round(gy) + dy, half * 2, 1);
        }
      }
      for (const c of this.casings) {
        const img = c.src.img; if (!img.complete || !img.naturalWidth) continue;
        const { w, h } = c.info;
        const f = c.rest > 0 ? 0 : Math.floor(c.t * 24) % c.info.frames;
        ctx.save(); ctx.globalAlpha = c.alpha; ctx.translate(Math.round(c.x), Math.round(c.y)); ctx.scale(c.s, c.s);
        ctx.drawImage(img, c.src.ox + f * w, c.src.oy, w, h, -w / 2, -h / 2 - 2, w, h);   // bottom edge sits on the ground
        ctx.restore();
      }
      for (const p of this.list) {
        const img = p.src.img;
        if (!img.complete || !img.naturalWidth) continue;
        const { w, h, pivot } = p.info;
        ctx.save();
        ctx.globalAlpha = p.alpha;
        ctx.translate(Math.round(p.x), Math.round(p.y));
        if (p.rotation) ctx.rotate(p.rotation);
        const fv = p.flipV || (p.autoFlipV && Math.cos(p.rotation) < 0);
        ctx.scale(p.flip ? -p.scale : p.scale, fv ? -p.scale : p.scale);
        ctx.drawImage(img, p.src.ox + p.frame * w, p.src.oy, w, h, -pivot[0], -pivot[1], w, h);
        ctx.restore();
      }
      ctx.imageSmoothingEnabled = smooth;
    }

    clear() { for (const p of this.list) p.done = true; this.list.length = 0; this.casings.length = 0; }
  }

  global.PixelFX = PixelFX;
  if (typeof module !== 'undefined') module.exports = PixelFX;
})(typeof window !== 'undefined' ? window : globalThis);
