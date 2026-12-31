/* What happens now and then on the maps. js/events.js decides when, js/map.js is the stage (look for "what only happens now and
 * then" to see what an event may give back), and w is everything it may use there. The mythic ones are in js/wonders.js.
 *
 * All places are pixels of the map, all times are milliseconds.
 */
(function () {
  "use strict";

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, k) => a + (b - a) * k;
  const ease = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2), easeOut = (k) => 1 - Math.pow(1 - k, 3);
  const part = (t, a, b) => clamp((t - a) / (b - a), 0, 1); // how much of the time from a to b is over
  const wrap = (v, n) => ((v % n) + n) % n;
  const turn = (n, ms, all, t) => n + (Math.floor(t / ms) % all); // the drawing that is on right now
  const words = (en, hu) => ({ en, hu });
  function canvas(w, h) {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    return [c, c.getContext("2d")];
  }
  const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5], dither = (x, y) => (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16;
  /* somebody who can speak: a point that a bubble may hang on */
  const mouth = (q, h = 12) => ({ now: () => ({ x: q.x, y: q.y - (q.up || 0), w: 10, h }) });
  /* a round, soft hole */
  function hole(r) {
    const [c, x] = canvas(r * 2 + 1, r * 2 + 1);
    for (let i = 0; i <= r * 2; i++) for (let k = 0; k <= r * 2; k++) if ((1 - Math.hypot(k - r, i - r) / (r + 0.5)) * 3.2 > dither(k, i)) x.fillRect(k, i, 1, 1);
    return c;
  }
  /* a point in the free part of the view */
  function somewhere(w, edge = 14) {
    const v = w.view();
    return { x: mix(v.x0 + edge, v.x1 - edge - 26, w.rnd()), y: mix(v.y0 + edge + 14, v.y1 - 4, w.rnd()) };
  }
  /* the nearest free place to a point, on land; for somebody of this size */
  function beside(w, x, y, wide, tall, from = 16) {
    const ids = w.ids(), { W } = w;
    for (let r = from; r < 90; r += 4)
      for (let i = 0; i < 16; i++) {
        const a = (i % 2 ? -1 : 1) * Math.ceil(i / 2) * 0.393, px = Math.round(x + Math.cos(a) * r), py = Math.round(y + Math.sin(a) * r * 0.7);
        if ([-wide / 2, 0, wide / 2].every((d) => ids[clamp(py, 0, W.h - 1) * W.w + clamp(Math.round(px + d), 0, W.w - 1)]) && w.free(px, py, wide, tall)) return { x: px, y: py };
      }
    return { x: Math.round(x + from), y: Math.round(y) };
  }
  window.CRAFT = { clamp, mix, ease, easeOut, part, wrap, turn, words, canvas, dither, mouth, hole, somewhere, beside };

  const H = (window.HAPPENINGS = {});

  /* ================================================================== any day */

  /* Fog lies on the map. A finger wipes it away, like on a window. */
  H.fog = (w) => {
    const { W, rnd } = w, [holes, hx] = canvas(W.w, W.h), [veil, vx] = canvas(1, 1), N = 192, CELL = 8, cols = Math.ceil(W.w / CELL), wiped = new Uint8Array(cols * Math.ceil(W.h / CELL));
    // two layers of it, made of round clouds
    const layers = [["#d3dde9", "#e6edf4", 26], ["#f4f8fc", "#ffffff", 15]].map(([a, b, most]) => {
      const [c, x] = canvas(N, N);
      for (let i = 0; i < most; i++) {
        const cx = rnd() * N, cy = rnd() * N, r = 16 + rnd() * 26;
        for (let y = -r; y < r; y++)
          for (let q = -r * 1.7; q < r * 1.7; q++) {
            const f = 1 - Math.hypot(q / 1.7, y) / r;
            if (f * 2.4 < dither(Math.round(q + cx), Math.round(y + cy))) continue;
            x.fillStyle = f > 0.5 && y < 0 ? b : a;
            x.fillRect(wrap(Math.round(q + cx), N), wrap(Math.round(y + cy), N), 1, 1);
          }
      }
      return c;
    });
    const brushes = new Map();
    function wipe(x, y, r) {
      r = Math.round(r);
      if (!brushes.has(r)) brushes.set(r, hole(r));
      hx.drawImage(brushes.get(r), Math.round(x) - r, Math.round(y) - r);
      for (let b = y - r * 0.7; b <= y + r * 0.7; b += CELL / 2) for (let a = x - r * 0.7; a <= x + r * 0.7; a += CELL / 2) if (a >= 0 && b >= 0 && a < W.w && b < W.h && Math.hypot(a - x, b - y) < r) wiped[((b / CELL) | 0) * cols + ((a / CELL) | 0)] = 1;
    }
    let t = 0, gone = 0, touched = false;
    const v = w.view(), cx = (v.x0 + v.x1) / 2 - 8, cy = mix(v.y0, v.y1, 0.42);
    const face = [[-9, -8], [9, -8], ...Array.from({ length: 15 }, (_, i) => [Math.cos(0.35 + (i / 14) * 2.44) * 15, Math.sin(0.35 + (i / 14) * 2.44) * 13])]; // somebody has already been at the window
    return {
      wipe(a, b) {
        if (gone) return false;
        const p = w.toArt(a.x, a.y), q = w.toArt(b.x, b.y), n = Math.max(1, Math.ceil(Math.hypot(p.x - q.x, p.y - q.y) / 3)), r = clamp(38 / w.view().z, 8, 22);
        for (let i = 1; i <= n; i++) wipe(mix(p.x, q.x, i / n), mix(p.y, q.y, i / n), r);
        return (touched = true);
      },
      step(dt) {
        t += dt;
        if (t > 900 && face.length && Math.floor(t / 70) !== Math.floor((t - dt) / 70)) {
          const [x, y] = face.shift();
          wipe(cx + x, cy + y, 2.6);
          if (!face.length && !touched) w.say({ now: () => ({ x: cx, y: cy - 14, w: 10, h: 4 }) }, words("Wipe here with your finger.", "Töröld le az ujjaddal!"), 4200);
        }
        if (gone) return (gone += dt) < 1500;
        const q = w.view();
        let all = 0, free = 0;
        for (let y = Math.max(0, q.y0) + 4; y < Math.min(W.h, q.y1); y += CELL) for (let x = Math.max(0, q.x0) + 4; x < Math.min(W.w, q.x1); x += CELL) all++, (free += wiped[((y / CELL) | 0) * cols + ((x / CELL) | 0)]);
        if (free / all < 0.6 && t < 48000) return true;
        gone = 1;
        w.say("me", touched ? words("Ah. There you are!", "Na végre, itt vagytok!") : words("There. Gone by itself.", "Na, magától is felszállt."), 4200);
        return true;
      },
      over(ctx, vw, vh) {
        const [ox, oy] = w.corner(), k = Math.min(1, Math.ceil(part(t, 0, 1300) * 5) / 5) * (gone ? 1 - Math.ceil(part(gone, 0, 1400) * 6) / 6 : 1), still = w.reduced();
        if (veil.width !== vw || veil.height !== vh) (veil.width = vw), (veil.height = vh);
        vx.globalCompositeOperation = "source-over";
        vx.fillStyle = "#c4d0de";
        vx.fillRect(0, 0, vw, vh);
        layers.forEach((c, i) => {
          const x0 = -wrap(ox + Math.round(still ? 0 : t * (0.004 + i * 0.005)), N), y0 = -wrap(oy + i * 60, N);
          for (let x = x0; x < vw; x += N) for (let y = y0; y < vh; y += N) vx.drawImage(c, x, y);
        });
        if (w.isNight()) (vx.fillStyle = "rgba(44,58,120,.62)"), vx.fillRect(0, 0, vw, vh);
        vx.globalCompositeOperation = "destination-out";
        vx.drawImage(holes, -ox, -oy);
        ctx.globalAlpha = k;
        ctx.drawImage(veil, 0, 0);
      },
    };
  };

  /* Sheep stand on the rails, and the train has to wait until somebody shoos them away. */
  H.sheep = (w) => {
    const line = w.lines[0], v = w.view(), rnd = w.rnd, mid = { x: (v.x0 + v.x1) / 2, y: mix(v.y0, v.y1, 0.5) };
    const seen = (p, m) => p.x > v.x0 + m && p.x < v.x1 - m && p.y > v.y0 + m && p.y < v.y1 - m;
    // the best place: in view, with nobody in front of it, and flat enough for a train
    let at = 0, best = 1e9;
    for (let d = 0; d < line.len; d += 6) {
      const p = w.onWay(line, d), q = w.onWay(line, d + 30), s = Math.hypot(p.x - mid.x, p.y - mid.y) + (seen(p, 16) ? 0 : 400) + (w.free(p.x, p.y + 6, 46, 24) ? 0 : 120) + Math.abs(q.y - p.y) * 2;
      if (s < best) [at, best] = [d, s];
    }
    const spot = w.onWay(line, at), car = w.onWay(line, line.d);
    if (!seen(car, -20) || wrap(at - line.d, line.len) > 170) line.d = wrap(at - 130, line.len); // the next train is just coming
    line.wait = 0;
    w.look(spot.x, spot.y, 1200);
    let t = 0, over = 0, spoke = 0;
    const BAA = [words("Baa!", "Bee!"), words("Do I have to?", "Muszáj?"), words("The grass is better here.", "De itt jobb a fű."), words("Fine, fine.", "Jól van na."), words("Baa. Humbug.", "Bee. Badarság."), words("I was here first.", "Én voltam itt előbb."), words("Is this seat taken?", "Ez a hely foglalt?")];
    const flock = Array.from({ length: 7 }, (_, i) => {
      const p = w.onWay(line, at + i * 6 - 6), side = i % 2 ? 1 : -1;
      return { n: "sheep0", x: p.x + (rnd() - 0.5) * 4, y: p.y + 3 + side * 3, side, flip: rnd() < 0.5, p: rnd() * 5000, away: 0, stubborn: i === 3, say: BAA[i] };
    });
    function shoo(q) {
      if (q.away) return;
      if (q.stubborn) return (q.stubborn = false), void w.say(mouth(q), words("No.", "Nem."), 2200);
      q.away = 1;
      w.say(mouth(q), q.say, 2000);
      w.puff(q.x, q.y - 3);
    }
    flock.forEach((q) => (q.tap = () => shoo(q)));
    const blocked = () => flock.some((q) => q.away < 500);
    return {
      things: () => flock,
      step(dt) {
        t += dt;
        for (const q of flock) {
          if (!q.away) {
            q.n = Math.sin((t + q.p) * 0.0016) > 0.2 ? "sheep1" : "sheep0";
            if (t > 40000 + q.p) shoo(q);
            continue;
          }
          q.away += dt;
          const k = Math.min(1, q.away / 1500), hop = (k * 4) % 1;
          if (k < 1) Object.assign(q, { n: "sheephop", up: Math.sin(hop * Math.PI) * 6, flip: q.side < 0 }), (q.x += q.side * dt * 0.012), (q.y += q.side * dt * 0.011 + (q.side < 0 ? 0 : dt * 0.003));
          else Object.assign(q, { n: Math.sin((t + q.p) * 0.0016) > -0.3 ? "sheep1" : "sheep0", up: 0 });
        }
        const gap = wrap(at - 14 - line.d, line.len);
        if (blocked()) {
          if (gap < 14 || gap > line.len - 40) {
            line.wait = 300;
            if (t - spoke > 6500) {
              spoke = t;
              const p = w.onWay(line, line.d);
              w.say({ now: () => ({ x: p.x, y: p.y, w: 16, h: 12 }) }, spoke < 14000 ? words("Toot! Toot!", "Tú-tú!") : words("We apologise for the delay.", "Elnézést kérünk a késésért."), 2600);
            }
          }
          return true;
        }
        if (!over) {
          line.wait = 0;
          line.boost = 1;
          w.say({ now: () => ({ ...w.onWay(line, line.d), w: 16, h: 12 }) }, words("Thank you! Only 40 minutes late.", "Köszönjük! Csak 40 perc a késés."), 5000);
        }
        over += dt;
        if (over > 9000 && over - dt <= 9000) flock.forEach((q) => w.puff(q.x, q.y - 4, 1));
        return over < 9000;
      },
    };
  };

  /* Cody has stolen the sausages. */
  H.sausage = (w) => {
    const home = w.byId.get("home"), usual = w.scenery.find((q) => q.f[0] === "cody0") || { x: home.x - 19, y: home.y + 2 }, q = { x: usual.x, y: usual.y, n: "codyrun0", reach: 34 };
    let t = 0, to = null, caught = 0, calm = 0, over = 0, dust = 0;
    const LINES = [words("Got me! Or did you?", "Megvagyok! Vagy mégsem?"), words("Two out of three!", "Kettő a háromból!"), words("Fine. We share.", "Jó, megfelezzük.")];
    w.say("me", words("Cody! That was dinner!", "Cody! Az a vacsora volt!"), 3800);
    q.tap = () => {
      if (over || calm > 0) return;
      w.burst(++caught < 3 ? "sparks" : "hearts", q.x, q.y - 8, 20);
      w.say(mouth(q, 14), LINES[caught - 1], caught < 3 ? 2200 : 4200);
      if (caught < 3) (calm = 700), (to = null);
      else (over = 1), Object.assign(q, { n: "codysit", up: 0, flip: false });
    };
    return {
      hides: (o) => o.f && o.f[0] === "cody0",
      things: () => [q],
      step(dt) {
        t += dt;
        if (over) return (over += dt) < 6500 || (w.puff(q.x, q.y - 5, 1), false);
        if (t > 45000) {
          over = 1;
          q.n = "codysit";
          w.say(mouth(q, 14), words("Too late. Burp.", "Elkéstél. Böff."), 4000);
          return true;
        }
        calm -= dt;
        if (!to || Math.hypot(to.x - q.x, to.y - q.y) < 5) {
          let n = 0;
          do to = somewhere(w, 18);
          while (++n < 12 && Math.hypot(to.x - q.x, to.y - q.y) < 60);
        }
        const far = Math.hypot(to.x - q.x, to.y - q.y), v = dt * (0.052 + caught * 0.016) * (calm > 0 ? 1.5 : 1);
        q.x += ((to.x - q.x) / far) * v;
        q.y += ((to.y - q.y) / far) * v;
        q.flip = to.x < q.x;
        q.n = turn("codyrun", 95, 3, t);
        q.up = [0, 3, 1][Math.floor(t / 95) % 3];
        if ((dust += dt) > 260) (dust = 0), w.puff(q.x + (q.flip ? 12 : -12), q.y - 2);
        return true;
      },
    };
  };

  /* All lamps go out, and only the house knows where the fuses are. */
  H.powercut = (w) => {
    const home = w.byId.get("home"), was = w.isNight() ? 1 : 0, eyes = [];
    let t = 0, clicks = 0, fixed = 0, told = 0;
    w.look(home.x, home.y - 14, 1300);
    const play = {
      dark: was,
      blackout: false,
      tap(p) {
        if (!play.blackout || Math.abs(p.x - home.x) > home.w / 2 + 6 || p.y > home.y + 8 || p.y < home.y - home.h - 8) return false;
        if (++clicks < 3) return w.say("home", clicks === 1 ? words("Click.", "Katt.") : words("Click, click. Hm.", "Katt, katt. Hm."), 1800), true;
        play.blackout = false;
        fixed = 1;
        w.burst("sparks", home.x, home.y - 14, 26);
        w.say("home", words("It was the fuse. It's always the fuse.", "A biztosíték volt. Mindig az."), 5200);
        return true;
      },
      step(dt) {
        t += dt;
        if (!was && t < 1500) play.dark = part(t, 0, 1500);
        if (fixed) {
          fixed += dt;
          if (!was && fixed > 9000) play.dark = 1 - part(fixed, 9000, 10500);
          return fixed < 10600;
        }
        if (t > 3600 && t < 4600) play.blackout = Math.floor(t / 90) % 3 > 0;
        if (t >= 4600 && !play.blackout) {
          play.blackout = true;
          w.shake(200);
          w.say("me", words("Who turned off the lights?", "Ki kapcsolta le a villanyt?"), 4200);
        }
        if (t > 14000 + told * 13000) told++, w.say("home", words("Psst! The fuse box is in here.", "Pszt! Itt van a biztosíték."), 5000);
        // somebody is looking at us
        if (t > 5600 && eyes.length < 7 && w.rnd() < dt / 1300) eyes.push({ ...somewhere(w), t, c: ["#ffe45e", "#b9ff7a", "#ffb04d"][eyes.length % 3] });
        for (let i = eyes.length - 1; i >= 0; i--) if (t - eyes[i].t > 5200) eyes.splice(i, 1);
        if (t > 90000) (clicks = 9), play.tap({ x: home.x, y: home.y - 5 });
        return true;
      },
      over() {
        if (play.blackout) for (const e of eyes) if ((t - e.t) % 1700 > 160) for (const d of [-2, 2]) w.dots(e.x + d, e.y, 1, 2, e.c);
      },
    };
    return play;
  };

  /* A page that says sorry. Nothing is broken, of course. */
  H.oops = (w) => {
    let t = 0, k = 0, over = 0, bar, line;
    const STEPS = [[0, words("Looking behind the sofa…", "Megnézem a kanapé mögött…")], [3200, words("Asking Cody…", "Megkérdezem Codyt…")], [6200, words("Cody knows nothing.", "Cody nem tud semmit.")], [9000, words("Turning it off and on again…", "Kikapcsolom, aztán vissza…")], [12500, words("It has been 99 % for a while now.", "Egy ideje 99 százalékon áll.")]];
    const shut = () => {
      if (over) return;
      over = 1;
      board.classList.add("off");
    };
    const board = w.board("oops", (b) => {
      const make = (tag, cls, text) => Object.assign(document.createElement(tag), { className: cls, textContent: text });
      const go = make("button", "btn gold", w.tr(words("Plug it back in", "Visszadugom")));
      go.type = "button";
      go.onclick = shut;
      line = make("p", "hint", w.tr(STEPS[k][1]));
      bar = make("p", "bar", "");
      b.replaceChildren(w.picture("oops", 3), make("h2", "", w.tr(words("Country not found", "Nincs meg az ország"))), make("p", "", w.tr(words("Somebody has tripped over the cable. Rajmi is working on it.", "Valaki átesett a kábelen. Rajmi már dolgozik rajta."))), bar, line, go);
    }, shut);
    return {
      step(dt) {
        t += dt;
        while (STEPS[k + 1] && t >= STEPS[k + 1][0]) line.textContent = w.tr(STEPS[++k][1]);
        const n = Math.min(20, Math.floor(easeOut(part(t, 0, 11000)) * 20));
        bar.textContent = "█".repeat(n) + "░".repeat(20 - n) + " " + Math.min(99, Math.round(part(t, 0, 11500) * 99)) + " %";
        if (t > 24000) shut();
        if (!over) return true;
        over += dt;
        return over < 420;
      },
      end: () => w.name(words("Everything works again", "Újra működik minden"), 5000),
    };
  };

  /* Cody has grown. A little. */
  H.giant = (w) => {
    const v = w.view(), [wide] = w.size("giantcody0"), q = { x: v.x - wide / 2, y: mix(v.y0, v.y1, 0.62), n: "giantcody0" }, PACE = 340;
    let t = 0, foot = 0, stop = 0, woofs = 0, since = 1e9, hard = 0;
    const SAY = [words("WOOF!", "VAU!"), words("Is that a ball? No, that's Bratislava.", "Az egy labda? Nem, az Pozsony."), words("I can smell the sea from here.", "Innen érzem a tenger szagát.")];
    q.tap = () => {
      if (stop > 0) return;
      stop = 1700;
      [since, hard] = [0, 2.6];
      w.shake(700);
      w.burst("hearts", q.x + wide * 0.36, q.y - 44, 24);
      w.say({ now: () => ({ x: q.x + wide * 0.3, y: q.y - 38, w: 10, h: 12 }) }, SAY[woofs++ % 3], 2400);
    };
    return {
      things: () => [q],
      /* whatever is standing around jumps when he puts down a paw */
      bend(x, y) {
        const k = hard * Math.sin(Math.PI * part(since, 0, 300)) * clamp(1.25 - Math.hypot(x - q.x, y - q.y) / 130, 0, 1);
        return [0, -Math.round(4 * k), 0];
      },
      step(dt) {
        t += dt;
        since += dt;
        if (stop > 0) {
          stop -= dt;
          q.n = "giantcodywoof";
          return true;
        }
        q.x += dt * 0.024;
        foot += dt;
        q.n = turn("giantcody", PACE, 4, foot);
        if (Math.floor(foot / PACE) !== Math.floor((foot - dt) / PACE)) {
          const front = Math.floor(foot / PACE) % 2;
          [since, hard] = [0, 1];
          w.shake(150);
          w.puff(q.x + (front ? wide * 0.26 : -wide * 0.24), q.y - 1);
          w.puff(q.x + (front ? wide * 0.32 : -wide * 0.32), q.y);
        }
        const now = w.view();
        if (q.x < now.x + now.w + wide / 2 + 6) return true;
        w.say("me", words("He only wanted to see the sea.", "Csak a tengert akarta látni."), 5000);
        return false;
      },
    };
  };

  /* The seven-headed dragon of the tales has landed on a castle. One tap for every head. */
  H.dragon = (w) => {
    const castle = w.byId.get("orava"), body = { x: castle.x, y: castle.y - castle.h + 7, n: "dragonbody0", front: castle.h + 2 }, [, tall] = w.size("dragonbody0"), away = { x: w.view().x + w.view().w + 40, y: w.view().y0 - 10 };
    const guest = { x: away.x, y: away.y, n: "dragon0" }, INK = "#23204a", G = ["#4d9a4a", "#74c05a"];
    let t = 0, phase = "come", left = 0, idle = 0;
    w.look(castle.x - 6, castle.y - 26, 1500);
    const SAY = [words("Ow!", "Au!"), words("Not the nose!", "Az orrom ne!"), words("Hey, that was my good side.", "Hé, ez volt a szebbik oldalam!"), words("I told you we should have stayed at home.", "Mondtam, hogy maradjunk otthon."), words("Who's next? Not me!", "Ki jön? Én nem!"), words("There's no princess here anyway.", "Úgysincs itt királylány."), words("All right, we're leaving!", "Jól van, megyünk már!")];
    const heads = Array.from({ length: 7 }, (_, i) => ({ i, a: (i - 3) / 3, hit: null, reach: 13, fire: 0 }));
    let hits = 0;
    const neck = () => ({ x: body.x - 2, y: body.y - tall + 6 });
    function pose(h) {
      const o = neck(), sway = Math.sin(t * 0.0017 + h.i * 1.9), long = 25 - Math.abs(h.a) * 4 + (h.i % 2 ? 5 : 0), drop = h.hit == null ? 0 : easeOut(part(t - h.hit, 0, 500));
      const a = h.a * 1.25 + sway * 0.09 + Math.sign(h.a || 1) * drop * 0.35, r = long * (1 - drop * 0.42);
      Object.assign(h, { x: o.x + Math.sin(a) * r * 1.35, y: o.y - Math.cos(a) * r + drop * 7 + 6, flip: h.i < 3 || (h.i === 3 && sway < 0), front: 0, n: h.hit != null ? "dragonheaddizzy" : h.fire > 0 ? "dragonheadfire" : "dragonhead" });
      h.front = body.y + body.front + 1 + h.i * 0.01 - h.y;
      return h;
    }
    function drawNecks() {
      const o = neck();
      for (const [size, c] of [[5, INK], [3, G[0]], [1, G[1]]])
        for (const h of heads) {
          const hx = h.x - (h.flip ? -3 : 3), hy = h.y - 4, mx = mix(o.x, hx, 0.35) + h.a * 5, my = mix(o.y, hy, 0.75);
          for (let i = 0; i <= 26; i++) {
            const k = i / 26, x = (1 - k) * (1 - k) * (o.x + h.a * 7) + 2 * k * (1 - k) * mx + k * k * hx, y = (1 - k) * (1 - k) * o.y + 2 * k * (1 - k) * my + k * k * hy;
            w.dots(x - (size >> 1), y - (size >> 1) - (size === 1 ? 1 : 0), size, size, c);
          }
        }
    }
    const necks = { draw: drawNecks, x: body.x, y: body.y, front: body.front + 0.5 };
    for (const h of heads)
      h.tap = () => {
        if (h.hit != null || phase !== "sit") return;
        h.hit = t;
        idle = 0;
        w.burst("sparks", h.x, h.y - 5, 12);
        w.say(mouth(h, 9), SAY[hits], 2600);
        if (++hits === 7) (phase = "leave"), (left = t);
      };
    return {
      things: () => (phase === "sit" || phase === "leave" ? [body, necks, ...heads.map(pose)] : []),
      above: () => (phase === "come" || phase === "go" ? [guest] : []),
      step(dt) {
        t += dt;
        const f = Math.floor(t / 190) % 2;
        if (phase === "come") {
          const k = part(t, 0, 3000), e = easeOut(k);
          Object.assign(guest, { n: "dragon" + f, x: mix(away.x, body.x + 4, e), y: mix(away.y, body.y - 6, e) + Math.sin(k * 9) * 6 * (1 - k) });
          if (k === 1) {
            phase = "sit";
            w.shake(420);
            for (const d of [-14, 0, 14]) w.puff(body.x + d, body.y, 1);
            w.say(mouth({ x: body.x, y: body.y - tall - 20 }), words("Is there a princess in?", "Van itthon királylány?"), 3600);
          }
        } else if (phase === "sit") {
          body.n = "dragonbody" + (Math.floor(t / 700) % 2);
          idle += dt;
          for (const h of heads) {
            if (h.fire > 0) {
              h.fire -= dt;
              const way = h.flip ? -1 : 1;
              if (w.rnd() < dt / 30) w.spark(h.x + way * 7, h.y - 4, way * (26 + w.rnd() * 16), -6 + w.rnd() * 10, ["#ffd25a", "#ff8a3c", "#e2483d"][Math.floor(w.rnd() * 3)], 420);
            } else if (h.hit == null && w.rnd() < dt / 26000) h.fire = 700;
          }
          if (idle > 45000) (phase = "leave"), (left = t), w.say(mouth({ x: body.x, y: body.y - tall - 20 }), words("Nobody plays with us. Bye!", "Senki se játszik velünk. Szia!"), 3000);
        } else if (phase === "leave" && t - left > 1900) {
          phase = "go";
          left = t;
          Object.assign(guest, { x: body.x, y: body.y - 4 });
          for (const d of [-14, 0, 14]) w.puff(body.x + d, body.y, 1);
        } else if (phase === "go") {
          const k = (t - left) / 3600;
          Object.assign(guest, { n: "dragon" + f, x: body.x - ease(Math.min(1, k)) * 190, y: body.y - 4 - Math.pow(k, 1.4) * 150 + Math.sin(k * 14) * (hits === 7 ? 9 : 3) });
          if (k > 1.25) {
            if (hits === 7) w.burst("sparks", castle.x, castle.y - 18, 34), w.say("orava", words("Thank you! I'll let the king know.", "Köszönöm! Szólok a királynak."), 5000);
            return false;
          }
        }
        return true;
      },
    };
  };

  /* Somebody borrows a landmark, and brings it back to the wrong place. It stays there for this visit. */
  H.ufo = (w) => {
    const { W, rnd } = w, v = w.view(), sea = w.ids(), seen = (m) => m.x > v.x0 + 12 && m.x < v.x1 - 12 && m.y > v.y0 + 30 && m.y < v.y1 - 6;
    const all = w.markers.filter((m) => m.kind === "landmark"), near = all.filter(seen), list = near.length ? near : all, prey = list[Math.floor(rnd() * list.length)];
    // out at sea, where there is room, and not too far away
    let to = null, best = 1e9;
    for (let i = 0; i < 900; i++) {
      const x = 20 + rnd() * (W.w - 40), y = 40 + rnd() * (W.h - 60), far = Math.hypot(x - prey.x, y - prey.y);
      if (far < 60 || !w.free(x, y, prey.w + 6, prey.h + 6, prey)) continue;
      let wet = 0;
      for (const [a, b] of [[0, 0], [-15, 0], [15, 0], [0, -12], [0, 8]]) wet += !sea[Math.round(y + b) * W.w + Math.round(x + a)];
      const s = far + (5 - wet) * 160 + (x > v.x0 + 14 && x < v.x1 - 14 && y > v.y0 + 34 && y < v.y1 - 8 ? 0 : 140);
      if (s < best) [to, best] = [{ x: Math.round(x), y: Math.round(y) }, s];
    }
    const ship = { x: v.x - 30, y: v.y0 + 10, n: "ufo0" }, up = () => ({ x: prey.x, y: prey.y - prey.h - 30 });
    let t = 0, shift = [0, 0, 0], beam = 0, home = false;
    w.look((prey.x + to.x) / 2, (prey.y + to.y) / 2 - 10, 1500);
    const say = (a, ms) => w.say(mouth(ship, 14), a, ms);
    return {
      above: () => (home ? [] : [ship]),
      bend: (x, y, who) => (who === prey ? [shift[0], shift[1] + (home || t > 11200 ? Math.round(Math.sin(t * 0.0021)) : 0), shift[2]] : [0, 0, 0]),
      ground() {
        if (t > 11200) w.dots(to.x - prey.w / 2 + 2, to.y, prey.w - 4, 1, "#bff0e4"); // it swims
      },
      over() {
        if (beam <= 0) return;
        const [ox, oy] = w.corner(), x = ship.x - ox, y = ship.y - oy, h = 40;
        for (let i = 0; i < h; i++) {
          w.ctx.fillStyle = `rgba(214,255,190,${(0.42 * beam * (1 - i / (h + 6))).toFixed(3)})`;
          w.ctx.fillRect(Math.round(x - 4 - i * 0.4), Math.round(y + i), 8 + Math.round(i * 0.8), 1);
        }
      },
      step(dt) {
        const was = t, at = (ms) => was < ms && t >= ms, hum = Math.sin(t * 0.004) * 2;
        t += dt;
        ship.n = "ufo" + (Math.floor(t / 160) % 2);
        const a = up(), b = { x: to.x, y: to.y - prey.h - 30 };
        if (t < 2600) {
          const k = easeOut(part(t, 0, 2600));
          Object.assign(ship, { x: mix(v.x - 30, a.x, k), y: mix(v.y0, a.y, k) + hum });
        } else if (t < 5400) {
          Object.assign(ship, { x: a.x, y: a.y + hum });
          beam = part(t, 2700, 3100);
          const k = ease(part(t, 3300, 5300));
          shift = [Math.round(Math.sin(t * 0.02) * k), Math.round(-26 * k), Math.sin(t * 0.004) * 0.12 * k];
        } else if (t < 9000) {
          const k = ease(part(t, 5400, 9000));
          Object.assign(ship, { x: mix(a.x, b.x, k), y: mix(a.y, b.y, k) - Math.sin(k * Math.PI) * 22 + hum });
          shift = [Math.round(ship.x - prey.x), Math.round(ship.y + 30 + prey.h - prey.y - 26), Math.sin(t * 0.004) * 0.14];
        } else if (!home) {
          const k = part(t, 10300, 11200);
          Object.assign(ship, t < 11600 ? { x: b.x, y: b.y + hum } : { x: b.x + Math.pow((t - 11600) / 1000, 3) * 60, y: b.y - Math.pow((t - 11600) / 1000, 2) * 60 });
          beam = 1 - part(t, 10000, 10400);
          shift = [to.x - prey.x, Math.round(to.y - prey.y - 26 * (1 - k * k)), k < 1 ? Math.sin(t * 0.004) * 0.1 : 0];
          if (t > 15500) home = true;
        }
        if (at(2700)) say(words("Ooh! Shiny.", "Ó! De szép."), 2400);
        if (at(3600)) w.say("me", words("Hey! That's not yours!", "Hé! Az nem a tiétek!"), 3600);
        if (at(9300)) say(words("Er… where did it stand?", "Hm… hol is állt ez?"), 2600);
        if (at(11200)) w.shake(260), w.ring(to.x, to.y), w.burst("rain", to.x, to.y - 3, 40);
        if (at(11700)) say(words("Looks fine. Go, go, go!", "Jó lesz ott. Nyomás!"), 2000);
        if (at(16500)) w.say(prey.id, words("I can see the sea from here!", "Innen látni a tengert!"), 5200);
        return true;
      },
    };
  };

  /* ================================================================== the real days of 2027 */

  /* 15 January, 9:00: the clocks inside all computers count to 1,800,000,000. */
  H.unix = (w) => {
    const GOAL = 1800000000, now = () => Date.now() / 1000, live = now() > GOAL - 900 && now() < GOAL; // whoever is here in the right quarter of an hour sees the real thing
    const home = w.byId.get("home"), start = live ? now() : GOAL - 13, spaced = (n) => String(Math.floor(n)).replace(/\B(?=(\d{3})+$)/g, "\u2009");
    let t = 0, party = 0, big;
    w.panel(false); // the terminal needs its place
    const count = () => Math.min(GOAL, live ? now() : start + t / 1000);
    const board = w.board("terminal", (b) => {
      const p = (cls, text) => b.appendChild(Object.assign(document.createElement("p"), { className: cls, textContent: text }));
      b.replaceChildren();
      p("", "$ date +%s");
      big = p("big", spaced(count()));
      if (party > 4600) p("", w.tr(words("The next round one: 17 March 2030. I'll wait.", "A következő kerek: 2030. március 17. Megvárom.")));
      else if (party) p("", w.tr(words("Happy birthday, second number 1,800,000,000!", "Boldog szülinapot, 1 800 000 000. másodperc!")));
      else p("", w.tr(words("Seconds since 1970. All computers count them.", "Másodpercek 1970 óta. Minden számítógép ezt számolja.")));
    });
    return {
      step(dt) {
        t += dt;
        big.textContent = spaced(count());
        if (!party && count() >= GOAL) {
          party = 1;
          board.words();
          board.classList.add("party");
          w.shake(300);
          for (const m of w.markers) if (m.up) w.burst("sparks", m.x, m.y - m.h / 2, 12);
        }
        if (party) party += dt;
        if (party > 4600 && party - dt <= 4600) board.words();
        if (party && Math.floor(party / 420) !== Math.floor((party - dt) / 420) && party < 6000) w.rocket(home.x + (w.rnd() - 0.5) * 120, home.y - 20 + w.rnd() * 60);
        return party < 11500;
      },
      over(ctx, vw, vh) {
        const [ox, oy] = w.corner(), r = party > 8500 ? (1 - part(party, 8500, 11300)) * 520 : ease(part(t, 0, 1500)) * 700;
        ctx.beginPath();
        ctx.arc(home.x - ox, home.y - oy, Math.max(0.1, r), 0, 6.284);
        ctx.clip();
        ctx.globalCompositeOperation = "color";
        ctx.fillStyle = "#35ff86";
        ctx.fillRect(0, 0, vw, vh);
        ctx.globalCompositeOperation = "multiply";
        ctx.fillStyle = "#86d8a0";
        ctx.fillRect(0, 0, vw, vh);
        ctx.globalCompositeOperation = "source-over";
        ctx.fillStyle = "rgba(3,22,11,.42)";
        for (let y = oy & 1; y < vh; y += 2) ctx.fillRect(0, y, vw, 1);
        if (w.reduced()) return;
        ctx.fillStyle = "rgba(150,255,190,.08)";
        ctx.fillRect(0, ((t * 0.05) % (vh + 60)) - 30, vw, 22);
      },
    };
  };

  /* The Nordic skiing world championships in Falun: every jump goes a bit too far. */
  H.falun = (w) => {
    const [hx, hy] = w.project([14.6, 60.9]).map(Math.round), hill = { x: hx, y: hy, n: "jumphill" }, [wide, tall] = w.size("jumphill"), lip = { x: hx + wide / 2 - 3, y: hy - 13 }, top = { x: hx - 5, y: hy - tall + 11 };
    const TO = [[17.6, 60.6, "128.5"], [21.4, 60.2, "164.0"], [27.5, 61.6, "402.5"]].map(([a, b, m]) => ((p) => ({ x: p[0], y: p[1], m }))(w.project([a, b])));
    const SAY = [words("What a jump!", "Micsoda ugrás!"), words("Splash. That was the sea.", "Placcs. Ez már a tenger volt."), words("Hello, Finland! Is this still Falun?", "Szia, Finnország! Ez még Falun?")];
    const q = { x: top.x, y: top.y, n: "jumper0", reach: 26 };
    let t = 0, k = 0, phase = "climb", since = 0, spins = 0, spin = 0;
    w.look(hx + 40, hy + 22, 1600);
    q.tap = () => phase === "fly" && !spin && ((spin = 1), spins++, w.burst("sparks", q.x, q.y - q.up, 14), w.say(mouth(q, 12), words("20 points for style!", "20 pont a stílusért!"), 2000));
    return {
      things: () => (phase === "land" || phase === "slide" ? [hill, q] : [hill]),
      above: () => (phase === "fly" ? [q] : []),
      step(dt) {
        t += dt;
        since += dt;
        const to = TO[k], go = (p) => ((phase = p), (since = 0));
        if (phase === "climb") {
          if (since > (k ? 1500 : 2200)) Object.assign(q, { n: "jumper0", turn: 0, up: 0 }), go("slide");
        } else if (phase === "slide") {
          const e = Math.pow(part(since, 0, 850), 1.7);
          Object.assign(q, { x: mix(top.x, lip.x, e), y: hy + 0.5, up: hy - mix(top.y, lip.y, Math.pow(e, 0.75)), n: "jumper1", turn: 0.35 * (1 - e) });
          if (e === 1) go("fly"), w.puff(lip.x, lip.y);
        } else if (phase === "fly") {
          const ms = 2300 + k * 900, e = part(since, 0, ms);
          if (spin) spin = Math.min(1, spin + dt / 520);
          Object.assign(q, { x: mix(lip.x, to.x, e), y: mix(hy, to.y, e), up: mix(hy - lip.y, 0, e) + Math.sin(Math.PI * Math.pow(e, 0.8)) * (24 + k * 14), n: "jumper" + (Math.floor(t / 260) % 2), turn: spin && spin < 1 ? spin * 6.283 : (e - 0.35) * 0.5 });
          if (e === 1) {
            spin = 0;
            go("land");
            Object.assign(q, { up: 0, turn: 0, n: "jumperland" });
            if (k === 1) w.ring(q.x, q.y), w.burst("rain", q.x, q.y - 3, 36);
            else w.burst("snow", q.x, q.y - 3, 26);
            w.say(mouth(q, 15), { en: to.m + " m! " + SAY[k].en, hu: to.m.replace(".", ",") + " m! " + SAY[k].hu }, 3600);
          }
        } else if (since > 3400) {
          w.puff(q.x, q.y - 5, 1);
          if (++k === TO.length) return false;
          go("climb");
        }
        return true;
      },
    };
  };

  /* 1 April 1927: Ferenc Puskás is born. A golden ball for his hundredth birthday. */
  H.puskas = (w) => {
    const { W, rnd } = w, own = W.names.indexOf("Hungary"), ids = w.ids(), inside = (x, y) => ids[Math.round(y) * W.w + Math.round(x)] === own;
    const v = w.view(), ball = { x: (v.x0 + v.x1) / 2 - 40, y: mix(v.y0, v.y1, 0.6), n: "goldball0", up: 0, vx: 0.07, vy: -0.03, vz: 0, reach: 32 }, goal = { x: 0, y: 0, n: "goal", front: -3 };
    let t = 0, goals = 0, roll = 0, pause = 0, over = 0, idle = 0;
    function place() {
      const q = w.view();
      for (let i = 0; i < 300; i++) {
        const x = mix(q.x0 + 20, q.x1 - 20, rnd()), y = mix(q.y0 + 26, q.y1 - 6, rnd());
        if (Math.hypot(x - ball.x, y - ball.y) > 60 && inside(x - 14, y) && inside(x + 14, y) && inside(x, y - 14) && (i > 280 || w.free(x, y, i < 180 ? 36 : 26, i < 180 ? 22 : 14))) return Object.assign(goal, { x: Math.round(x), y: Math.round(y) });
      }
    }
    place();
    const score = () => w.count(goals ? words("84 + " + goals + (goals === 1 ? " goal" : " goals"), "84 + " + goals + " gól") : words("84 goals in 85 matches", "84 gól 85 meccsen"));
    score();
    ball.tap = () => {
      if (over) return;
      idle = 0;
      // mostly towards the goal: this is his ball after all
      const a = Math.atan2(goal.y - 5 - ball.y, goal.x - ball.x) + (rnd() - 0.5) * 0.7;
      Object.assign(ball, { vx: Math.cos(a) * 0.2, vy: Math.sin(a) * 0.2, vz: 0.075 });
      w.burst("sparks", ball.x, ball.y - ball.up - 3, 12);
    };
    w.say(mouth(ball, 9), words("Your turn. Kick me!", "Te jössz. Rúgj meg!"), 4200);
    return {
      things: () => [goal, ball],
      step(dt) {
        t += dt;
        idle += dt;
        if (over) {
          over += dt;
          if (Math.floor(over / 380) !== Math.floor((over - dt) / 380) && over < 5000) w.rocket(goal.x + (rnd() - 0.5) * 90, goal.y - 16);
          return over < 8000;
        }
        if (pause > 0) {
          if ((pause -= dt) <= 0) place();
          return true;
        }
        const q = w.view(), keep = (x, y) => inside(x, y) && x > q.x0 - 2 && x < q.x1 + 2 && y > q.y0 + 8 && y < q.y1 + 6;
        const nx = ball.x + ball.vx * dt, ny = ball.y + ball.vy * dt;
        if (keep(nx, ny)) (ball.x = nx), (ball.y = ny);
        else if (keep(ball.x - ball.vx * dt, ny)) ball.vx *= -1;
        else if (keep(nx, ball.y - ball.vy * dt)) ball.vy *= -1;
        else {
          // the map has moved away from under it
          const a = Math.atan2((q.y0 + q.y1) / 2 - ball.y, (q.x0 + q.x1) / 2 - ball.x);
          Object.assign(ball, { vx: Math.cos(a) * 0.12, vy: Math.sin(a) * 0.12, x: ball.x + Math.cos(a) * dt * 0.12, y: ball.y + Math.sin(a) * dt * 0.12 });
        }
        ball.up = Math.max(0, ball.up + ball.vz * dt);
        ball.vz = ball.up > 0 ? ball.vz - 0.00016 * dt : Math.abs(ball.vz) > 0.03 ? Math.abs(ball.vz) * 0.55 : 0;
        const speed = Math.hypot(ball.vx, ball.vy), slow = Math.pow(speed > 0.06 ? 0.55 : 0.93, dt / 1000);
        if (speed > 0.02) (ball.vx *= slow), (ball.vy *= slow);
        roll += speed * dt;
        ball.n = turn("goldball", 5, 4, ball.vx < 0 ? 4e6 - roll : roll);
        if (Math.abs(ball.x - goal.x) < 13 && ball.y < goal.y + 2 && ball.y > goal.y - 11 && ball.up < 15) {
          goals++;
          score();
          pause = 2600;
          Object.assign(ball, { vx: 0, vy: 0, vz: 0, up: 0, x: goal.x + (rnd() - 0.5) * 8, y: goal.y - 3 });
          w.shake(320);
          w.burst("sparks", goal.x, goal.y - 10, 40);
          w.say(mouth(goal, 20), goals < 3 ? words("GOOOAL!", "GÓÓÓL!") : words("A hat-trick! Happy 100th birthday, Öcsi!", "Mesterhármas! Boldog 100. szülinapot, Öcsi!"), goals < 3 ? 2400 : 7000);
          if (goals === 3) over = 1;
          else ball.vx = 0.05;
        }
        if (idle > 60000) return w.puff(goal.x, goal.y - 8, 1), w.puff(ball.x, ball.y - 4, 1), false;
        return true;
      },
    };
  };

  /* The song contest in Burgas, on the Black Sea. */
  H.burgas = (w) => {
    const [x, y] = w.project([27.2, 42.1]).map(Math.round), stage = { x, y: y + 6, n: "showstage0", front: 6 }, was = w.isNight() ? 1 : 0, [, tall] = w.size("showstage0");
    const list = w.markers.filter((m) => m.kind === "landmark"), pick = () => list.splice(Math.floor(w.rnd() * list.length), 1)[0], tens = pick(), twelve = pick();
    let t = 0;
    const play = {
      dark: was,
      things: () => [stage],
      step(dt) {
        const last = t, at = (ms) => last < ms && t >= ms, say = (a, ms) => w.say(mouth({ x, y: stage.y - tall }, 4), a, ms);
        t += dt;
        play.dark = was || (t < 24000 ? part(t, 0, 1800) : 1 - part(t, 24000, 25600));
        stage.n = turn("showstage", 260, 3, t);
        if (at(60)) w.look(x - 20, y - 26, 1500);
        if (at(2600)) say(words("Good evening, Europe! Can you hear us?", "Jó estét, Európa! Halljátok?"), 3400);
        if (at(6600)) say(words("Our ten points go to…", "Tíz pontot kap…"), 2400);
        if (at(12800)) w.look(x - 20, y - 26, 1300);
        if (at(14600)) say(words("And our twelve points go to…", "És tizenkét pontot kap…"), 2600);
        for (const [ms, m, n] of [[9000, tens, 10], [17400, twelve, 12]]) {
          if (at(ms)) w.look(m.x, m.y - m.h / 2, 1300);
          if (at(ms + 1350)) {
            for (const d of [-8, 0, 8]) w.burst(n === 12 ? "hearts" : "sparks", m.x + d, m.y - m.h / 2, 26);
            w.shake(n * 20);
            w.say(m.id, n === 12 ? words("Twelve points! I'd like to thank my roof.", "Tizenkét pont! Köszönöm a tetőmnek.") : words("Ten points! Me? Really?", "Tíz pont! Nekem? Tényleg?"), n === 12 ? 6000 : 2600);
          }
        }
        if (t > 18800 && t < 23000 && Math.floor(t / 420) !== Math.floor(last / 420)) w.rocket(twelve.x + (w.rnd() - 0.5) * 70, twelve.y - twelve.h * 0.7);
        return t < 25700;
      },
      over(ctx) {
        // beams of light over the sea
        const [ox, oy] = w.corner(), k = play.dark;
        ctx.globalCompositeOperation = "lighter";
        ["255,80,150", "80,200,255", "255,210,90", "150,110,255"].forEach((c, i) => {
          const a = Math.sin(t * 0.0011 + i * 1.7) * 0.75, x0 = x + (i - 1.5) * 12 - ox, y0 = stage.y - tall * 0.72 - oy;
          for (let r = 0; r < 130; r += 1) {
            const wide = 3 + r * 0.15;
            ctx.fillStyle = `rgba(${c},${(0.4 * k * (1 - r / 130)).toFixed(3)})`;
            ctx.fillRect(Math.round(x0 + Math.sin(a) * r - wide / 2), Math.round(y0 - Math.cos(a) * r), Math.round(wide), 1);
          }
        });
      },
    };
    return play;
  };

  /* The world swimming championships: in the Danube, where else. */
  H.danube = (w) => {
    const river = w.lines.find((q) => q.way === "river"), rnd = w.rnd, CAPS = ["R", "B", "Y", "G"], NAMES = [words("Red wins!", "Nyert a piros!"), words("Blue wins!", "Nyert a kék!"), words("Yellow wins!", "Nyert a sárga!"), words("Green wins!", "Nyert a zöld!")];
    const lanes = CAPS.map((c, i) => ({ c, i, side: (i - 1.5) * 7, d: 0, v: 0, n: "swim" + c + "0", x: 0, y: 0, p: rnd() * 6 }));
    const bridges = ["lanchid", "erzsebet", "szabadsag", "margit"].map((id) => w.byId.get(id)).filter(Boolean);
    const divers = bridges.slice(0, 3).map((b, i) => ({ b, x: b.x + (i % 2 ? 7 : -8), y: b.y + 9, top: b.h * 0.62 + 6, n: "diver0", t: -1, wait: 3500 + i * 5200, front: 2 }));
    const lead = () => lanes.reduce((a, q) => (q.d > a.d ? q : a));
    let t = 0, won = null, late = 0;
    const jump = (q) => q.t < 0 && (q.t = 0);
    divers.forEach((q) => (q.tap = () => jump(q)));
    lanes.forEach((q) => (q.tap = () => ((q.v += 0.012), w.burst("rain", q.x, q.y - 3, 12), w.say(mouth(q, 8), words("Faster!", "Gyorsabban!"), 1200))));
    const place = (q) => {
      const a = w.onWay(river, q.d), b = w.onWay(river, Math.min(river.len, q.d + 5)), dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1;
      Object.assign(q, { x: a.x + (dy / l) * q.side * -1, y: a.y + 3 + (dx / l) * q.side, flip: dx < 0 });
    };
    lanes.forEach(place);
    w.look(lanes[0].x, lanes[0].y + 40, 1300);
    return {
      things: () => [...lanes, ...divers.filter((q) => q.t < 2600).flatMap((q) => (q.cards ? [q, q.cards] : [q]))],
      step(dt) {
        const before = t;
        t += dt;
        if (before < 1500 && t >= 1500) w.say(mouth(lanes[1], 8), words("On your marks… splash!", "Vigyázz, kész, placcs!"), 2000);
        for (const q of lanes) {
          if (t > 2600) {
            q.v = mix(q.v, 0.0085 + 0.0035 * Math.sin(t * 0.0006 * (1 + q.i * 0.21) + q.p), dt / 900);
            q.d = Math.min(river.len - 2, q.d + q.v * dt);
          }
          place(q);
          q.n = turn("swim" + q.c, 170, 3, t + q.p * 300);
          if (!won && q.d >= river.len - 3) {
            won = q;
            w.burst("rain", q.x, q.y - 3, 40);
            w.burst("sparks", q.x, q.y - 8, 40);
            w.say(mouth(q, 9), NAMES[q.i], 5000);
          }
        }
        if (t > 4200 && t < 9000 && Math.floor(t / 1200) !== Math.floor(before / 1200)) w.look(lead().x, lead().y + 14, 1200);
        for (const q of divers) {
          if (q.t < 0) {
            if (t > q.wait) jump(q);
            continue;
          }
          q.t += dt;
          const e = part(q.t, 0, 1150);
          if (e < 1) Object.assign(q, { n: "diver" + (e < 0.16 ? 1 : e < 0.42 ? 2 : e < 0.66 ? 3 : 4), up: Math.max(0, q.top * (1 - e * e) + Math.sin(Math.PI * e) * 17) });
          else {
            q.up = 0;
            q.n = "splash" + Math.min(2, Math.floor((q.t - 1150) / 170));
            if (!q.cards) {
              q.cards = { x: q.x, y: q.y - 15, n: "cards10", front: 60 };
              w.ring(q.x, q.y);
              w.burst("rain", q.x, q.y - 4, 26);
            }
          }
          if (q.t > 2600) Object.assign(q, { t: -1, wait: t + 4000 + rnd() * 6000, n: "diver0", up: q.top, cards: null });
        }
        for (const q of divers) if (q.t < 0) q.up = q.top;
        if (won) late += dt;
        return late < 6500;
      },
    };
  };

  /* The Tour starts in Edinburgh. One of them has taken a wrong turn. */
  H.cyclists = (w) => {
    const WAY = [[-3.2, 55.95], [-2.9, 54.9], [-2.4, 53.2], [-2.9, 52], [-1, 51.6], [1.2, 51.2], [2, 50.8], [2.35, 48.9], [0.6, 47], [-0.5, 44.8], [1.6, 43.7], [5, 43.6], [6.2, 45], [5.2, 47.2], [2.9, 48.6]].map((p) => w.project(p));
    const pts = [];
    WAY.forEach(([x, y], i) => pts.push({ x, y, d: i ? pts[i - 1].d + Math.hypot(x - WAY[i - 1][0], y - WAY[i - 1][1]) : 0 }));
    const len = pts[pts.length - 1].d, along = (d) => {
      let i = 1;
      while (i < pts.length - 1 && pts[i].d < d) i++;
      const a = pts[i - 1], b = pts[i], k = clamp((d - a.d) / (b.d - a.d), 0, 1);
      return { x: mix(a.x, b.x, k), y: mix(a.y, b.y, k), dx: b.x - a.x };
    };
    const field = ["R", "G", "B", "W", "R", "B"].map((c, i) => ({ c, d: -i * 13, n: "rider" + c + "0", x: 0, y: 0 })), home = w.byId.get("home"), rest = beside(w, home.x, home.y + 6, 24, 20, 26);
    const lost = { x: rest.x + 70, y: rest.y + 26, n: "riderY0", reach: 26, flip: true }, route = [rest, ...[[16.4, 48.4], [11.5, 48.4], [6, 48.6]].map((p) => ({ x: w.project(p)[0], y: w.project(p)[1] })), { x: pts[7].x + 16, y: pts[7].y + 4 }];
    let t = 0, phase = "come", since = 0, leg = 0, asks = 0, over = 0;
    w.look(home.x + 4, home.y - 14, 1300);
    const say = (a, ms) => w.say(mouth(lost, 18), a, ms), send = () => ((phase = "go"), (since = 0), say(words("Left at Vienna, then straight on. Thanks!", "Bécsnél balra, aztán egyenesen. Kösz!"), 3400));
    lost.tap = () => phase === "ask" && send();
    return {
      things: () => [...field.filter((q) => q.d > 0 && q.d < len), lost],
      step(dt) {
        t += dt;
        since += dt;
        for (const q of field) {
          q.d += dt * 0.017;
          const p = along(q.d);
          Object.assign(q, { x: p.x, y: p.y + 4, flip: p.dx < 0, n: turn("rider" + q.c, 170, 2, t + q.d * 20) });
          if (q.d > len + 30 && phase !== "home") q.d -= len + 90; // another lap until he is back
        }
        if (phase === "come") {
          const k = easeOut(part(since, 0, 2600));
          Object.assign(lost, { x: mix(rest.x + 70, rest.x, k), y: mix(rest.y + 26, rest.y, k), n: turn("riderY", 170, 2, t) });
          if (k === 1) (phase = "ask"), (since = 7000);
        } else if (phase === "ask") {
          Object.assign(lost, { n: turn("riderlost", 1500, 2, t), flip: false });
          if (since > 9000) (since = 0), say([words("Excuse me, which way to Paris?", "Elnézést, merre van Párizs?"), words("Is this Edinburgh?", "Ez itt Edinburgh?"), words("I think I've taken a wrong turn.", "Azt hiszem, rosszul kanyarodtam.")][asks++ % 3], 4200);
          if (asks > 3 && since > 6000) send();
        } else if (phase === "go") {
          const b = route[leg + 1], far = Math.hypot(b.x - lost.x, b.y - lost.y), v = dt * 0.042;
          lost.n = turn("riderY", 90, 2, t);
          lost.flip = b.x < lost.x;
          if (Math.floor(t / 300) !== Math.floor((t - dt) / 300)) w.puff(lost.x + 9, lost.y - 2);
          if (Math.floor(since / 1100) !== Math.floor((since - dt) / 1100)) w.look(lost.x - 26, lost.y - 8, 1100);
          if (far <= v) {
            leg++;
            if (leg === route.length - 1) {
              phase = "home";
              since = 0;
              w.burst("sparks", lost.x, lost.y - 10, 40);
              say(words("Paris! What did I miss?", "Párizs! Lemaradtam valamiről?"), 5200);
            }
          } else (lost.x += ((b.x - lost.x) / far) * v), (lost.y += ((b.y - lost.y) / far) * v);
        } else {
          lost.n = "riderlost0";
          over += dt;
          if (over < 4600 && Math.floor(over / 400) !== Math.floor((over - dt) / 400)) w.rocket(lost.x + (w.rnd() - 0.5) * 60, lost.y - 20);
          return over < 7000;
        }
        return true;
      },
    };
  };

  /* Racing weekend at the Hungaroring, and somebody is stuck behind the late train. */
  H.race = (w) => {
    const line = w.lines[0], v = w.view(), q = { x: 0, y: 0, n: "racecar0", reach: 28 };
    // the train comes from where somebody is looking
    let best = 1e9, at = line.d;
    for (let d = 0; d < line.len; d += 8) {
      const p = w.onWay(line, d), s = Math.hypot(p.x - (v.x0 + v.x1) / 2, p.y - mix(v.y0, v.y1, 0.55));
      if (s < best) [at, best] = [d, s];
    }
    line.d = wrap(at + 40, line.len);
    line.boost = 0;
    let t = 0, n = 0, phase = "stuck", since = 0, passed = 0, fast = 0;
    const behind = () => wrap(line.d - line.tail - 26, line.len), say = (a, ms) => w.say(mouth(q, 11), a, ms);
    const GRUMBLE = [words("Beep! There's a train on my racing line!", "Dudu! Vonat van az ideális íven!"), words("Box, box! Or at least a level crossing!", "Box, box! Vagy legalább egy sorompó!"), words("Race control? It's slower than the safety car.", "Versenyirányítás? Ez lassabb, mint a biztonsági autó.")];
    let where = wrap(behind() - 60, line.len);
    q.tap = () => {
      if (phase !== "stuck") return;
      phase = "pass";
      since = 0;
      fast = 0.03;
      say(words("Vrooom!", "Brrrm!"), 1400);
      for (let i = 0; i < 5; i++) w.puff(q.x + (q.flip ? 12 : -12) + i, q.y - 2 - i);
    };
    return {
      things: () => [q],
      step(dt) {
        t += dt;
        since += dt;
        if (phase === "stuck") {
          const gap = wrap(behind() - where, line.len);
          where = wrap(where + Math.min(gap > line.len / 2 ? 0 : gap, dt * 0.05), line.len);
          if (since > (n ? 8500 : 1700)) (since = 0), say(GRUMBLE[n++ % 3], 3800);
          if (t > 70000) return w.puff(q.x, q.y - 4, 1), false;
        } else {
          fast = Math.min(0.17, fast + dt * 0.00012);
          where = wrap(where + fast * dt, line.len);
          if (!w.reduced()) w.follow(q.x, q.y - 10, dt * 2);
          if (Math.floor(t / 70) !== Math.floor((t - dt) / 70)) w.puff(q.x + (q.flip ? 13 : -13), q.y - 2);
          if (since > 2500 && wrap(behind() - where, line.len) < 60) {
            // once around the country, and there it is again
            passed++;
            const lap = (since / 1000).toFixed(1);
            phase = "stuck";
            since = 0;
            t = Math.min(t, 40000);
            if (passed === 2) {
              w.burst("sparks", q.x, q.y - 8, 50);
              say({ en: "Lap record: " + lap + " seconds. I'm taking the bus home.", hu: "Körrekord: " + lap.replace(".", ",") + " másodperc. Hazafelé busszal megyek." }, 6000);
              phase = "done";
            } else say(words("Not again!", "Már megint ez!"), 2600);
          }
          if (phase === "done") phase = "slow";
        }
        if (phase === "slow") {
          fast = 0.012;
          if (since > 6500) return w.puff(q.x, q.y - 4, 1), false;
        }
        const p = w.onWay(line, where), side = phase === "pass" ? 9 : 0;
        Object.assign(q, { x: p.x, y: p.y + 2 + side * Math.min(1, since / 400), flip: p.dx < 0, n: "racecar" + (Math.floor(t / 90) % 2) });
        return true;
      },
    };
  };

  /* 2 August 2027: total in the south of Spain and in parts of Tunisia, almost half in Budapest. Here everybody gets the whole thing. */
  H.eclipse = (w) => {
    const WAY = [[-25, 38.4], [-6.3, 36.4], [-0.6, 35.6], [10.8, 34.6], [20.1, 32], [32.6, 25.8], [40, 21.5]].map((p) => w.project(p)), was = w.isNight() ? 1 : 0, FULL = [11500, 17500], END = 29000;
    let t = 0;
    const cover = () => (t < FULL[0] ? part(t, 1500, FULL[0]) : t < FULL[1] ? 1 : 1 - part(t, FULL[1], END - 1500)); // how much of the sun is gone
    const cody = w.scenery.find((q) => q.f[0] === "cody0"), at = (last, ms) => last < ms && t >= ms;
    const play = {
      dark: was,
      step(dt) {
        const last = t;
        t += dt;
        play.dark = Math.max(0, Math.pow(cover(), 2.2) * 0.97);
        if (at(last, 1500)) w.say("me", words("Eclipse glasses on. And no peeking!", "Szemüveget fel! Leskelődni tilos!"), 4800);
        if (at(last, 8200)) w.say("home", words("Is it bedtime already?", "Máris alvás van?"), 3400);
        if (at(last, FULL[0] + 500) && cody) w.say(cody, words("Awoooo?", "Vaúúú?"), 3000);
        if (at(last, FULL[0] + 3700)) w.say("me", words("Wow.", "Hűha."), 2200);
        if (at(last, FULL[1] + 900) && cody) w.say(cody, words("I did that. You're welcome.", "Én ugattam vissza. Nincs mit."), 4200);
        if (at(last, END - 3800)) w.say("me", words("The next total one over Hungary: 2081. Save the date!", "A következő teljes nálunk: 2081. Írd be a naptárba!"), 6500);
        return t < END + 2600;
      },
      ground() {
        // the shadow of the moon runs from the Atlantic to the Nile
        const k = part(t, 5000, 24000) * (WAY.length - 1), i = Math.min(WAY.length - 2, Math.floor(k)), x = mix(WAY[i][0], WAY[i + 1][0], k - i), y = mix(WAY[i][1], WAY[i + 1][1], k - i);
        if (t < 5000 || t > 24000) return;
        for (const [r, c] of [[30, "rgba(6,8,30,.28)"], [22, "rgba(6,8,30,.38)"], [15, "rgba(6,8,30,.62)"]]) for (let b = -r * 0.62; b <= r * 0.62; b++) {
          const a = Math.sqrt(Math.max(0, 1 - Math.pow(b / (r * 0.62), 2))) * r;
          w.dots(x - a, y + b, Math.round(a * 2), 1, c);
        }
      },
      above() {
        const v = w.view(), x = Math.round((v.x0 + v.x1) / 2 - 8), y = Math.round(v.y0 + 62), up = Math.round(-90 * (1 - easeOut(part(t, 0, 1400))) - 90 * ease(part(t, END, END + 1800))), way = t < FULL[0] ? 1 - part(t, 1500, FULL[0]) : t < FULL[1] ? 0 : -part(t, FULL[1], END - 1500);
        if (t > FULL[0] && t < FULL[1]) return [{ n: "corona" + (Math.floor(t / 420) % 2), x, y: y + 7 }, { n: "moondisc", x, y: y - 3 }];
        return [{ n: "sunbig", x, y: y + up }, ...(Math.abs(way) < 1 ? [{ n: "moondisc", x: x + way * 25, y: y - 3 + up - Math.abs(way) * 5 }] : [])];
      },
    };
    return play;
  };

  /* 7 August: a big one flies past, as far away as the moon. It is very sorry. */
  H.asteroid = (w) => {
    const v = w.view(), q = { x: v.x - 40, y: v.y + 30, n: "asteroid0", reach: 30 }, from = { x: v.x - 34, y: v.y0 - 4 }, to = { x: v.x + v.w + 40, y: mix(v.y0, v.y1, 0.8) };
    let t = 0, says = 0;
    const SAY = [words("390,000 km. I measured it twice.", "390 000 km. Kétszer is megmértem."), words("Is that the Balaton? So pretty.", "Az ott a Balaton? De szép."), words("I'm not as big as I look.", "Nem is vagyok olyan nagy."), words("Could you not tap me? I'm ticklish.", "Ne bökdöss, csiklandós vagyok!")];
    q.tap = () => (w.burst("sand", q.x, q.y - 22, 26), w.say(mouth({ get x() { return q.x; }, get y() { return q.y - 34; } }, 12), SAY[says++ % SAY.length], 3200));
    const who = { now: () => ({ x: q.x, y: q.y - 34, w: 10, h: 12 }) };
    return {
      ground() {
        // its shadow, far below
        for (let b = -9; b <= 9; b++) {
          const a = Math.sqrt(1 - Math.pow(b / 9.5, 2)) * 27;
          w.dots(q.x + 14 - a, q.y + 46 + b, Math.round(a * 2), 1, "rgba(18,28,62,.3)");
        }
      },
      above: () => [q],
      bend: (x, y) => [Math.hypot(x - q.x - 14, y - q.y - 46) < 60 ? Math.round(Math.sin(t * 0.05 + x)) : 0, 0, 0],
      step(dt) {
        const last = t, at = (ms) => last < ms && t >= ms;
        t += dt;
        const k = part(t, 0, 17500);
        Object.assign(q, { x: mix(from.x, to.x, k), y: mix(from.y, to.y, k) + Math.sin(t * 0.0013) * 5, n: turn("asteroid", 520, 4, t) });
        if (w.rnd() < dt / 45) w.spark(q.x - 20 + w.rnd() * 20, q.y - 40 + w.rnd() * 20, -26 - w.rnd() * 14, -16, ["#ffd25a", "#b9a58c", "#8d7a66"][Math.floor(w.rnd() * 3)], 900);
        if (at(3200)) w.say(who, words("Sorry! Sorry. Only passing through.", "Bocsánat! Csak átutazóban."), 4200);
        if (at(8800)) w.say(who, words("Please don't get up for me.", "Fel se álljanak miattam."), 3600);
        if (at(13000)) w.say(who, words("Lovely planet. Bye!", "Szép bolygó. Viszlát!"), 3600);
        return k < 1;
      },
    };
  };

  /* The only Friday the 13th of the year. A black cat crosses the map, and everything is a little bit wrong until somebody strokes it. */
  H.friday13 = (w) => {
    const v = w.view(), q = { x: v.x1 - 14, y: mix(v.y0, v.y1, 0.66), n: "blackcat0", flip: true, reach: 28 }, line = w.lines[0], pace = line.pace;
    let t = 0, way = -1, strokes = 0, over = 0, sit = 0;
    w.title(words("Meromies", "Emkélek"));
    w.count(words("13 countries so far", "Eddig 13 ország"));
    line.pace = -pace; // the train runs backwards
    if (w.reduced()) q.x = (v.x0 + v.x1) / 2;
    const PURR = [words("Purr.", "Dorr."), words("Purrrr. A bit to the left.", "Dorrrr. Kicsit balrább."), words("All right, I'll put it back.", "Na jó, visszacsinálom.")];
    const right = () => ((line.pace = pace), w.title(null), w.count(null));
    q.tap = () => {
      if (over) return;
      sit = 2300;
      w.burst("hearts", q.x, q.y - 8, 14);
      w.say(mouth(q, 14), PURR[strokes++], 2600);
      if (strokes === 3) (over = 1), right(), w.shake(200);
    };
    return {
      upside: (m) => !over && (m.kind === "flag" || (m.kind === "home" && t > 3000)),
      bend: (x, y, who) => [0, 0, !over && who && who.kind === "landmark" ? (Math.round(x) % 2 ? 0.13 : -0.13) * Math.min(1, t / 1500) : 0],
      things: () => [q],
      end: right,
      step(dt) {
        t += dt;
        if (t > 1200 && t - dt <= 1200) w.say(mouth(q, 14), words("Miaow. Isn't it a lovely Friday?", "Miau. Milyen szép ez a péntek!"), 3800);
        if (over) return (over += dt) < 7000 || (w.puff(q.x, q.y - 5, 1), false);
        if (sit > 0 || w.reduced()) return (sit -= dt), true;
        const now = w.view();
        q.x += way * dt * 0.021;
        q.n = turn("blackcat", 170, 4, t);
        if (way < 0 ? q.x < now.x0 + 12 : q.x > now.x1 - 12) way = -way;
        q.flip = way < 0;
        q.y = clamp(q.y + Math.sin(t * 0.0006) * dt * 0.004, now.y0 + 30, now.y1);
        return true;
      },
    };
  };

  /* The handball world championship: the towns throw goals at each other. */
  H.handball = (w) => {
    const v = w.view(), rnd = w.rnd, towns = w.markers.filter((m) => m.kind === "landmark"), seen = towns.filter((m) => m.x > v.x0 + 10 && m.x < v.x1 - 10 && m.y > v.y0 + 24 && m.y < v.y1 - 4), list = seen.length > 1 ? seen : towns;
    let pair = [list[0], list[1]], far = -1;
    for (const a of list) for (const b of list) {
      const d = Math.hypot(a.x - b.x, a.y - b.y), s = d > 200 ? 200 - d : d;
      if (a.x < b.x && s > far && a !== b) [pair, far] = [[a, b], s];
    }
    const [A, B] = pair, side = [A, B].map((m, i) => ({ m, way: i ? -1 : 1, p: { x: m.x + (i ? -1 : 1) * (m.w / 2 + 10), y: m.y + 5, n: (i ? "throwB" : "throwR") + "0", flip: !!i }, goal: { x: m.x + (i ? 1 : -1) * 4, y: m.y + 15, n: "minigoal", front: 6 }, goals: 0 }));
    const keepers = side.map((s) => ({ x: s.goal.x, y: s.goal.y, n: "keeper0", front: 7, flip: s.way < 0 })), ball = { x: 0, y: 0, n: "handball", reach: 34 };
    let t = 0, turnOf = 0, since = -1200, fly = null, over = 0;
    const score = () => ((s) => w.count(words(s, s)))(w.nameOf(A.id) + " " + side[0].goals + " : " + side[1].goals + " " + w.nameOf(B.id));
    score();
    w.look((A.x + B.x) / 2, (A.y + B.y) / 2, 1200);
    ball.tap = () => {
      if (!fly || fly.saved) return;
      fly.saved = true;
      w.burst("sparks", ball.x, ball.y - ball.up, 14);
      w.say(mouth(ball, 6), words("Saved!", "Kivédted!"), 1600);
    };
    return {
      things: () => [...side.flatMap((s) => [s.p, s.goal]), ...keepers],
      above: () => (fly ? [ball] : []),
      step(dt) {
        t += dt;
        since += dt;
        const s = side[turnOf], o = side[1 - turnOf], keeper = keepers[1 - turnOf], name = turnOf ? "throwB" : "throwR";
        if (over) {
          over += dt;
          const winner = side[0].goals > side[1].goals ? side[0] : side[1];
          winner.p.up = Math.abs(Math.sin(over * 0.008)) * 8;
          if (over < 5200 && Math.floor(over / 420) !== Math.floor((over - dt) / 420)) w.rocket(winner.m.x + (rnd() - 0.5) * 60, winner.m.y - 20);
          return over < 7500;
        }
        s.p.n = name + (since < 0 ? 0 : since < 480 ? 1 : since < 900 ? 2 : 0);
        s.p.up = since > 0 && since < 620 ? Math.sin((since / 620) * Math.PI) * 11 : 0;
        if (since > 460 && !fly) fly = { x: s.p.x + s.way * 7, y: s.p.y, h: 22, wide: rnd() < 0.3, saved: false, ms: 1500 };
        if (!fly) return true;
        const k = part(since, 460, 460 + fly.ms), ex = o.goal.x - (fly.wide ? o.way * 26 : 0), e = k;
        if (fly.saved) {
          fly.back = (fly.back || 0) + dt;
          Object.assign(ball, { x: ball.x + s.way * -0.05 * dt, up: Math.max(0, ball.up + (0.06 - fly.back * 0.00022) * dt) });
        } else Object.assign(ball, { x: mix(fly.x, ex, e), y: mix(fly.y, o.goal.y + 2, e), up: mix(fly.h, 6, e) + Math.sin(Math.PI * e) * (30 + far * 0.16) });
        keeper.n = k > 0.82 && k < 1 ? "keeper1" : "keeper0";
        if (k < 1 || (fly.saved && fly.back < 900)) return true;
        const goal = !fly.saved && !fly.wide;
        if (goal) {
          s.goals++;
          score();
          w.burst("sparks", o.goal.x, o.goal.y - 8, 26);
          w.say(mouth(s.p, 19), s.goals > 3 ? words("And that's the final whistle!", "És vége a meccsnek!") : words("Goal!", "Gól!"), s.goals > 3 ? 4200 : 1500);
        } else if (!fly.saved) w.say(mouth(keeper, 17), words("Wide. Phew.", "Mellé. Huh."), 1500);
        fly = null;
        s.p.up = 0;
        since = -900;
        turnOf = 1 - turnOf;
        if (goal && s.goals === 4) over = 1;
        return true;
      },
    };
  };
})();
