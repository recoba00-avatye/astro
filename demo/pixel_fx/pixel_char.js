/* PixelChar — 행열(열 x 행) 스프라이트 시트 캐릭터
 *
 * 캐릭터 정의(JSON):
 * { name, image, cols, rows, scale, pivot:[발x, 발y] (프레임 안 px), body:[몸폭, 키] (px), face: 1(오른쪽을 봄) | -1,
 *   anims: { idle:{row,start,count,fps,loop,hit?, image?, cols?, rows?}, attack:{...}, cast, hit, death, walk } }
 *   - start+count 가 열 수를 넘으면 다음 행으로 이어짐
 *   - anim 에 image/cols/rows 를 넣으면 그 애니만 다른 파일(한 줄 시트 등)을 씀
 *
 *   const c = await PixelChar.create(def);  c.x = 100; c.y = 300; c.facing = 1;
 *   c.play('attack', { onHit(){...}, onEnd(){...} });
 *   c.update(dt); c.draw(ctx);  c.anchor('center' | 'feet' | 'head');  c.fxScale (이펙트 배율)
 *   fx_scale: 고해상도 캐릭터(배율 1)일 때 이펙트 배율. 비우면 키로 자동
 */
(function (global) {
  'use strict';

  function loadImage(src) {
    return new Promise((res) => {
      if (!src) return res(null);
      const img = new Image();
      img.onload = () => res(img);
      img.onerror = () => res(null);
      img.src = src;
    });
  }

  class PixelChar {
    static async create(def, resolve) {
      const c = new PixelChar(def);
      const url = (s) => (resolve ? resolve(s) : s);
      c.image = await loadImage(url(def.image));
      for (const [k, a] of Object.entries(def.anims || {}))
        if (a.image) c.animImages[k] = await loadImage(url(a.image));
      c.play('idle');
      return c;
    }

    constructor(def) {
      this.def = def;
      this.image = null;
      this.animImages = {};
      this.x = 0; this.y = 0; this.facing = 1;
      this.direction = 'down';
      this.scale = def.scale || 3;
      this.anim = null; this.t = 0; this.frame = 0;
      this.flash = 0; this.shake = 0; this.alpha = 1; this.dead = false;
      this.offsetX = 0;   // for dashes
    }

    get frameW() { const a = this._a(); const img = this._img(); return img ? img.naturalWidth / (a.cols || this.def.cols) : 32; }
    get frameH() { const a = this._a(); const img = this._img(); return img ? img.naturalHeight / (a.rows || this.def.rows) : 32; }
    _a() { return (this.def.anims || {})[this.anim] || { row: 0, start: 0, count: 1, fps: 1, loop: true }; }
    _img() { return this.animImages[this.anim] || this.image; }

    has(name) { return !!(this.def.anims || {})[name]; }

    /** 이펙트 배율: def.fx_scale, 없으면 키(body)로 자동 (이펙트는 32px 캐릭터 기준으로 그려짐) */
    get fxScale() {
      if (this.def.fx_scale) return +this.def.fx_scale;
      const bh = (this.def.body && this.def.body[1]) || this.frameH * 0.8;
      return Math.max(1, Math.round(bh * this.scale / 26));
    }

    play(name, cb = {}) {
      if (!this.has(name)) {
        // missing animation: still fire callbacks so skills keep flowing
        if (cb.onHit) setTimeout(() => cb.onHit(), 120);
        if (cb.onEnd) setTimeout(() => cb.onEnd(), 260);
        return false;
      }
      this.anim = name; this.t = 0; this.frame = 0;
      this.cb = cb; this.hitSent = false;
      const a = this._a();
      if ((a.hit || 0) === 0 && cb.onHit && a.hit !== undefined) { this.hitSent = true; cb.onHit(); }
      return true;
    }

    hurt() { this.flash = 0.1; this.shake = 0.2; if (!this.dead) this.play('hit', { onEnd: () => this.play('idle') }); }

    die() { this.dead = true; this.play('death'); }

    revive() { this.dead = false; this.alpha = 1; this.play('idle'); }

    update(dt) {
      this.flash -= dt; this.shake -= dt;
      const a = this._a();
      this.t += dt;
      let f = Math.floor(this.t * (a.fps || 8));
      if (f >= a.count) {
        if (a.loop) f %= a.count;
        else {
          f = a.count - 1;
          if (!this.ended) {
            this.ended = true;
            const cb = this.cb || {};
            if (cb.onHit && !this.hitSent) { this.hitSent = true; cb.onHit(); }
            if (cb.onEnd) cb.onEnd();
            if (!cb.onEnd && this.anim !== 'death') this.play('idle');
          }
        }
      } else this.ended = false;
      this.frame = f;
      if (!this.hitSent && a.hit !== undefined && f >= a.hit && this.cb && this.cb.onHit) { this.hitSent = true; this.cb.onHit(); }
    }

    /** world point on the body. kind: feet | center | head */
    anchor(kind) {
      const s = this.scale, d = this.def;
      const bh = (d.body && d.body[1]) || this.frameH * 0.8;
      const x = this.x + this.offsetX;
      if (kind === 'feet') return { x, y: this.y };
      if (kind === 'head') return { x, y: this.y - bh * s - 2 * s };
      return { x, y: this.y - bh * s * 0.5 };
    }

    draw(ctx) {
      const img = this._img();
      if (!img) return;
      const a = this._a(), d = this.def;
      const cols = a.cols || d.cols;
      const fw = this.frameW, fh = this.frameH;
      const idx = (a.start || 0) + this.frame;
      const row = a.row ?? (a.directional ? ({ up: 0, diagonal: 1, down: 2, side: 3 }[this.direction] ?? 2) : 0);
      const cx = idx % cols, cy = row + Math.floor(idx / cols);
      const piv = d.pivot || [fw / 2, fh - 1];
      const flip = (this.facing * (d.face || 1)) < 0;
      const sx = this.shake > 0 ? Math.round(Math.sin(performance.now() / 18) * this.scale) : 0;
      ctx.save();
      ctx.imageSmoothingEnabled = false;
      ctx.globalAlpha = this.alpha;
      ctx.translate(Math.round(this.x + this.offsetX + sx), Math.round(this.y));
      ctx.scale(flip ? -this.scale : this.scale, this.scale);
      ctx.drawImage(img, cx * fw, cy * fh, fw, fh, -piv[0], -piv[1] - 1, fw, fh);
      if (this.flash > 0) {
        ctx.globalCompositeOperation = 'source-atop';
      }
      ctx.restore();
      if (this.flash > 0) {
        // white flash: redraw silhouette brightened
        ctx.save();
        ctx.globalAlpha = 0.85;
        ctx.filter = 'brightness(4) saturate(0)';
        ctx.translate(Math.round(this.x + this.offsetX + sx), Math.round(this.y));
        ctx.scale(flip ? -this.scale : this.scale, this.scale);
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(img, cx * fw, cy * fh, fw, fh, -piv[0], -piv[1] - 1, fw, fh);
        ctx.restore();
      }
    }
  }

  global.PixelChar = PixelChar;
  if (typeof module !== 'undefined') module.exports = PixelChar;
})(typeof window !== 'undefined' ? window : globalThis);
