<!doctype html>
<html lang="uk">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
  <meta http-equiv="Pragma" content="no-cache" />
  <meta http-equiv="Expires" content="0" />
  <title>я тебе кохаю</title>
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%;
      height: 100vh;
      height: 100dvh;
      background: #040203;
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: "Consolas", "JetBrains Mono", "SF Mono", "Menlo", "Courier New", monospace;
      user-select: none;
      -webkit-user-select: none;
    }
    canvas {
      display: block;
      max-width: 100vw;
      max-height: 100vh;
      max-height: 100dvh;
      width: auto;
      height: auto;
      opacity: 0;
      transition: opacity 0.65s ease;
    }
    canvas.ready { opacity: 1; }
    .loader {
      position: fixed;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #ff98c8;
      font-size: 13px;
      letter-spacing: 0.08em;
      background: #040203;
      transition: opacity 0.45s ease;
      pointer-events: none;
    }
    .loader.hidden { opacity: 0; }
  </style>
</head>
<body>
  <div class="loader" id="loader">створюю букет...</div>
  <canvas id="scene"></canvas>

  <script>
    // ======= НАЛАШТУВАННЯ =======
    const DEFAULT_HUD_TITLE = "я тебе кохаю"; // Підпис зліва внизу (можна "diamondart.dev" або ?hud=...)
    const DEFAULT_CUSTOM_TEXT = "";           // "" — оригінальний ASCII-арт; або напр. "ятебекохаю" (чи ?text=...)
    const ANIMATE_SPARKLES = true;            // М'яке мерехтіння іскорок на букеті
    // ============================

    const params = new URLSearchParams(window.location.search);
    const HUD_TITLE = (params.get("hud") || DEFAULT_HUD_TITLE).trim() || DEFAULT_HUD_TITLE;
    const CUSTOM_TEXT = (params.get("text") || DEFAULT_CUSTOM_TEXT);
    document.title = HUD_TITLE;

    // Інтеграція з Telegram Mini App
    const tg = window.Telegram && window.Telegram.WebApp;
    if (tg) {
      tg.ready();
      tg.expand();
      if (tg.setHeaderColor) tg.setHeaderColor("#040203");
      if (tg.setBackgroundColor) tg.setBackgroundColor("#040203");
    }

    // ======= ПАРАМЕТРИ З PYTHON-СКРИПТА =======
    const WIDTH = 1080, HEIGHT = 1920;
    const BACKGROUND = [4, 2, 3];
    const SEED = 11;
    const VIEW_WIDTH = 1.0;

    const LILIES = [
      [0.53, 0.59, 0.00, [0.03, 0.62, 0.78], 0.52,  8.0, -0.373, 0.9943, 1.0465, 0, [ 0.03, 0.74, 0.67]],
      [0.29, 1.13, 0.06, [-0.50, 0.42, 0.75], 0.49, 22.0, -1.732, 0.9218, 0.9738, 1, [-0.40, 0.55, 0.73]]
    ];
    const PETAL_WIDTH = 0.31, SEPAL_WIDTH = 0.23;
    const PETAL_STEPS = [132, 40];
    const PETAL_PROFILE = [
      [24.0, 42.87, 61.74, 80.69, 101.64, 126.47],
      [27.85, 48.65, 67.52, 88.39, 111.26, 136.1]
    ];
    const PETAL_SPREAD = 0.983, STAMEN_SCALE = 0.9756;
    const PETAL_CUP = 0.17, PETAL_RUFFLE = 0.05;
    const FILAMENT_REACH = 0.70, FILAMENT_SPREAD = 0.24, PISTIL_REACH = 0.84;
    const ANTHER_LENGTH = 0.13, ANTHER_RADIUS = 0.016;
    const ANTHER_BLEND = 0.9, ANTHER_LIFT = 0.6;

    const BUD_BASE = [0.69, 1.31, 0.03], BUD_AXIS = [0.36, 0.90, 0.25];
    const BUD_LENGTH = 0.56, BUD_RADIUS = 0.098, BUD_TWIST = 50.0;
    const BUD_NOD = -1.903, BUD_GLOW = 0.9239;

    const STEMS = [
      [[[0.54, 0.66], [0.56, 0.98], [0.60, 1.38], [0.61, 1.84]], 0.010],
      [[[0.33, 1.17], [0.44, 1.36], [0.56, 1.58], [0.59, 1.84]], 0.009],
      [[[0.69, 1.31], [0.68, 1.47], [0.65, 1.64], [0.62, 1.84]], 0.008]
    ];
    const STEM_DEPTH = -0.04;

    const LEAVES = [
      [[[0.55, 0.84], [0.68, 0.76], [0.82, 0.71], [0.95, 0.62]], 0.034,  60.0, -0.02],
      [[[0.58, 1.34], [0.72, 1.24], [0.85, 1.16], [0.97, 1.03]], 0.030, -50.0,  0.02],
      [[[0.56, 1.50], [0.43, 1.43], [0.30, 1.37], [0.17, 1.24]], 0.030,  40.0,  0.03],
      [[[0.60, 1.64], [0.68, 1.50], [0.78, 1.42], [0.90, 1.36]], 0.024, -30.0,  0.04]
    ];
    const LEAF_FOLD = 0.25;

    const FIBERS = 120;
    const FIBER_ROOT = [0.60, 1.84];
    const FIBER_TARGETS = [
      [0.53, 0.64], [0.33, 1.17], [0.69, 1.31], [0.93, 0.63], [0.96, 1.04], [0.12, 1.30],
      [0.10, 0.92], [0.88, 0.90], [0.42, 0.82], [0.82, 1.38], [0.58, 0.75], [0.45, 1.05],
      [0.25, 1.42], [0.75, 1.02]
    ];
    const FIBER_WIDTH = 0.0045;

    const SWAY = 4.949, ROLL = 0.6046;
    const CAUSTIC = 1.3, CAUSTIC_SHARPNESS = 10, CAUSTIC_ANGLE = 1.7136;
    const SPARKLES = 300, GLITTER = 140, GLITTER_SPREAD = 0.22, SPARK_ARM = 0.7;
    const DETAIL_CELL = 3.5e-5;

    const SMOKE_LIGHT = 430.0;
    const SMOKE_LINES = [4, 12];
    const SMOKE_SHARPNESS = 10;
    const SMOKE_ANGLE = 1.7136;
    const SMOKE_VEIL = 0.45, SMOKE_EDGE = 0.9, SMOKE_WISP = 0.8, SMOKE_HAZE = 0.03;
    const SMOKE_COVER = [0.18, 0.58];
    const SMOKE_REACH = 0.13, SMOKE_AURA = 1.8, SMOKE_TOP = 0.40;

    const CHAR_SIZE = 8, LINE_HEIGHT = 0.95;
    const CELL_FILL = 0.45, SMOOTHING = 0.6;
    const BRIGHTNESS = 1.1, CHAR_GAIN = 1.0, EXPOSURE = 1.0;
    const WHITE_POINT = [520.0, 1800.0];
    const NEON_SHARE = 0.45;
    const GLOW_RADII = [2, 7, 22];
    const GLOW_GAINS = [0.40, 0.36, 0.24];

    const PETAL_PINK = [242, 98, 162], PETAL_DEEP = [208, 46, 124];
    const PETAL_RIM = [255, 228, 242], PETAL_MIDRIB = [255, 196, 218], PETAL_THROAT = [255, 232, 224];
    const PETAL_LIGHT = 0.53, RIM_LIGHT = 1.0, MIDRIB_LIGHT = 0.5, THROAT_LIGHT = 0.30;
    const VEINS = 7, VEIN_LIGHT = 0.45;
    const BUD_PINK = [238, 120, 164], BUD_DEEP = [214, 74, 136], BUD_LIGHT = 0.65, SEAM_LIGHT = 1.4;
    const STEM_COLOR = [186, 228, 160], STEM_LIGHT = 0.45;
    const LEAF_COLOR = [160, 214, 146], LEAF_RIM = [236, 255, 224], LEAF_LIGHT = 0.60;
    const FIBER_COLORS = [[214, 240, 180], [255, 238, 204], [255, 214, 168], [255, 192, 212]];
    const FIBER_CHANCE = [0.35, 0.30, 0.20, 0.15];
    const FIBER_LIGHT = 1.1;
    const FILAMENT_COLOR = [255, 230, 222], PISTIL_COLOR = [252, 238, 220], FILAMENT_LIGHT = 2.4;
    const STIGMA_COLOR = [246, 214, 206];
    const ANTHER_COLORS = [
      [[104, 20, 50], [178, 52, 88]],
      [[150, 78, 34], [232, 150, 72]]
    ];
    const SMOKE_COPPER = [218, 110, 132], SMOKE_ROSE = [240, 136, 182], SMOKE_CREST = [255, 214, 232];
    const SPARK_COLOR = [255, 250, 255];
    const NEON_GLOW = [255, 105, 170];
    const KIND_GLOW = [0.22, 0.65, 0.50, 0.55, 0.45, 0.20, 2.2, 0.5];

    const HUD_SIZE = 25, HUD_MARGIN = 56;
    const HUD_COLOR = "rgb(190,190,190)";
    const HUD_DIM = "rgb(130,130,130)";
    const FONT_STACK = `"Consolas", "JetBrains Mono", "SF Mono", "Menlo", "Courier New", "DejaVu Sans Mono", monospace`;

    const SMOKE_M = 0, PETAL_M = 1, GREEN_M = 2, FILAMENT_M = 3, ANTHER_M = 4, STIGMA_M = 5, SPARK_M = 6, PISTIL_M = 7;
    const RAMPS = [" .,:;~", ".,:;+*#", ".,:;+*", ".:+*", ".:;+*", ".:+*", ".+*", "=+*"];
    const LUMA0 = 0.30, LUMA1 = 0.59, LUMA2 = 0.11;
    const TAU = Math.PI * 2;
    const HALF = HEIGHT / WIDTH / 2;

    // ======= МАТЕМАТИКА ТА ДОПОМІЖНІ ФУНКЦІЇ =======
    function createRNG(seed) {
      let state = (seed >>> 0) || 1;
      let spare = null;
      const rand = () => {
        state = (state + 0x6D2B79F5) | 0;
        let t = Math.imul(state ^ (state >>> 15), 1 | state);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
      return {
        random: rand,
        uniform: (a, b) => a + (b - a) * rand(),
        integers: (lo, hi) => lo + Math.floor(rand() * (hi - lo)),
        normal: (mu = 0, sigma = 1) => {
          if (spare !== null) { const v = spare; spare = null; return mu + sigma * v; }
          const u1 = Math.max(rand(), 1e-12);
          const u2 = rand();
          const mag = Math.sqrt(-2.0 * Math.log(u1));
          spare = mag * Math.sin(TAU * u2);
          return mu + sigma * mag * Math.cos(TAU * u2);
        },
        choiceProb: probs => {
          const r = rand();
          let acc = 0;
          for (let i = 0; i < probs.length; i++) {
            acc += probs[i];
            if (r <= acc) return i;
          }
          return probs.length - 1;
        }
      };
    }

    const clamp = (v, lo, hi) => v < lo ? lo : (v > hi ? hi : v);
    const radians = d => d * Math.PI / 180;
    const smoothstep = (lo, hi, x) => {
      const t = clamp((x - lo) / (hi - lo), 0, 1);
      return t * t * (3 - 2 * t);
    };
    const world = (x, y, z = 0) => [x - 0.5, HALF - y, z];

    function norm3(x, y, z) {
      const l = Math.max(Math.hypot(x, y, z), 1e-9);
      return [x / l, y / l, z / l];
    }
    function cross3(ax, ay, az, bx, by, bz) {
      return [ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx];
    }

    const LIGHT_DIR = norm3(-0.30, 0.60, 0.74);

    function matMul3(A, B) {
      const C = new Float32Array(9);
      for (let r = 0; r < 3; r++) {
        for (let c = 0; c < 3; c++) {
          C[r * 3 + c] = A[r * 3] * B[c] + A[r * 3 + 1] * B[3 + c] + A[r * 3 + 2] * B[6 + c];
        }
      }
      return C;
    }
    function matT3(A) {
      return new Float32Array([A[0], A[3], A[6], A[1], A[4], A[7], A[2], A[5], A[8]]);
    }
    function matVec3(M, x, y, z) {
      return [
        M[0] * x + M[1] * y + M[2] * z,
        M[3] * x + M[4] * y + M[5] * z,
        M[6] * x + M[7] * y + M[8] * z
      ];
    }
    function rotation(axis, angle) {
      const [x, y, z] = norm3(axis[0], axis[1], axis[2]);
      const c = Math.cos(angle), s = Math.sin(angle), k = 1 - c;
      return new Float32Array([
        c + x * x * k, x * y * k - z * s, x * z * k + y * s,
        y * x * k + z * s, c + y * y * k, y * z * k - x * s,
        z * x * k - y * s, z * y * k + x * s, c + z * z * k
      ]);
    }
    function flowerFrame(axis, spin) {
      const [ax, ay, az] = norm3(axis[0], axis[1], axis[2]);
      const [sx, sy, sz] = norm3(...cross3(ax, ay, az, 0, 0, 1));
      const [fx, fy, fz] = cross3(sx, sy, sz, ax, ay, az);
      const c = Math.cos(spin), s = Math.sin(spin);
      return new Float32Array([
        c * sx + s * fx, c * sy + s * fy, c * sz + s * fz,
        ax, ay, az,
        c * fx - s * sx, c * fy - s * sy, c * fz - s * sz
      ]);
    }

    function valueNoise(x, y, seed) {
      const xi = Math.floor(x), yi = Math.floor(y);
      const fx = smoothstep(0, 1, x - xi);
      const fy = smoothstep(0, 1, y - yi);
      const s74 = seed * 74.7;
      const hash = (i, j) => {
        const h = Math.sin((xi + i) * 127.1 + (yi + j) * 311.7 + s74) * 43758.5453;
        return h - Math.floor(h);
      };
      const t = hash(0, 0) + (hash(1, 0) - hash(0, 0)) * fx;
      const b = hash(0, 1) + (hash(1, 1) - hash(0, 1)) * fx;
      return t + (b - t) * fy;
    }
    function fbm(x, y, octaves, seed) {
      let total = 0, amp = 0.5, norm = 0;
      for (let k = 0; k < octaves; k++) {
        total += amp * valueNoise(x, y, seed + k);
        norm += amp;
        x = x * 2.03 + 1.7;
        y = y * 2.03 + 9.2;
        amp *= 0.5;
      }
      return total / norm;
    }

    function bezier(pts, n) {
      const out = new Float32Array(n * 3);
      const p0 = pts[0], p1 = pts[1], p2 = pts[2], p3 = pts[3];
      for (let i = 0; i < n; i++) {
        const t = i / (n - 1), mt = 1 - t;
        const w0 = mt * mt * mt, w1 = 3 * mt * mt * t, w2 = 3 * mt * t * t, w3 = t * t * t;
        out[i * 3]     = w0 * p0[0] + w1 * p1[0] + w2 * p2[0] + w3 * p3[0];
        out[i * 3 + 1] = w0 * p0[1] + w1 * p1[1] + w2 * p2[1] + w3 * p3[1];
        out[i * 3 + 2] = w0 * p0[2] + w1 * p1[2] + w2 * p2[2] + w3 * p3[2];
      }
      return out;
    }

    function pathGradient(path, n) {
      const grad = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        const i0 = i === 0 ? 0 : (i === n - 1 ? n - 2 : i - 1);
        const i1 = i === 0 ? 1 : (i === n - 1 ? n - 1 : i + 1);
        const f = (i === 0 || i === n - 1) ? 1.0 : 0.5;
        grad[i * 3]     = (path[i1 * 3]     - path[i0 * 3])     * f;
        grad[i * 3 + 1] = (path[i1 * 3 + 1] - path[i0 * 3 + 1]) * f;
        grad[i * 3 + 2] = (path[i1 * 3 + 2] - path[i0 * 3 + 2]) * f;
      }
      return grad;
    }

    function sheetArea(grid, nU, nV) {
      const area = new Float32Array(nU * nV);
      for (let u = 0; u < nU; u++) {
        const u0 = u === 0 ? 0 : (u === nU - 1 ? nU - 2 : u - 1);
        const u1 = u === 0 ? 1 : (u === nU - 1 ? nU - 1 : u + 1);
        const fu = (u === 0 || u === nU - 1) ? 1.0 : 0.5;
        for (let v = 0; v < nV; v++) {
          const v0 = v === 0 ? 0 : (v === nV - 1 ? nV - 2 : v - 1);
          const v1 = v === 0 ? 1 : (v === nV - 1 ? nV - 1 : v + 1);
          const fv = (v === 0 || v === nV - 1) ? 1.0 : 0.5;
          const a = (u1 * nV + v) * 3, b = (u0 * nV + v) * 3;
          const c = (u * nV + v1) * 3, d = (u * nV + v0) * 3;
          const dux = (grid[a] - grid[b]) * fu, duy = (grid[a + 1] - grid[b + 1]) * fu, duz = (grid[a + 2] - grid[b + 2]) * fu;
          const dvx = (grid[c] - grid[d]) * fv, dvy = (grid[c + 1] - grid[d + 1]) * fv, dvz = (grid[c + 2] - grid[d + 2]) * fv;
          const cx = duy * dvz - duz * dvy, cy = duz * dvx - dux * dvz, cz = dux * dvy - duy * dvx;
          area[u * nV + v] = Math.hypot(cx, cy, cz);
        }
      }
      return area;
    }

    function tube(path, n, radiusArr, around) {
      const grad = pathGradient(path, n);
      const total = n * around;
      const pos = new Float32Array(total * 3);
      const nrm = new Float32Array(total * 3);
      const area = new Float32Array(total);
      const cosA = new Float32Array(around), sinA = new Float32Array(around);
      for (let j = 0; j < around; j++) {
        const ang = (TAU * j) / around;
        cosA[j] = Math.cos(ang);
        sinA[j] = Math.sin(ang);
      }
      for (let i = 0; i < n; i++) {
        const gx = grad[i * 3], gy = grad[i * 3 + 1], gz = grad[i * 3 + 2];
        const seg = Math.hypot(gx, gy, gz);
        const [tx, ty, tz] = norm3(gx, gy, gz);
        const rx = Math.abs(tz) > 0.9 ? 1 : 0, rz = Math.abs(tz) > 0.9 ? 0 : 1;
        const [sx, sy, sz] = norm3(...cross3(tx, ty, tz, rx, 0, rz));
        const [ux, uy, uz] = cross3(tx, ty, tz, sx, sy, sz);
        const rad = radiusArr[i];
        const aCell = seg * rad * TAU / around;
        const px = path[i * 3], py = path[i * 3 + 1], pz = path[i * 3 + 2];
        for (let j = 0; j < around; j++) {
          const ca = cosA[j], sa = sinA[j];
          const nx = ca * sx + sa * ux, ny = ca * sy + sa * uy, nz = ca * sz + sa * uz;
          const idx = i * around + j;
          nrm[idx * 3] = nx; nrm[idx * 3 + 1] = ny; nrm[idx * 3 + 2] = nz;
          pos[idx * 3] = px + rad * nx; pos[idx * 3 + 1] = py + rad * ny; pos[idx * 3 + 2] = pz + rad * nz;
          area[idx] = aCell;
        }
      }
      return { pos, nrm, area };
    }

    function boxBlurGrid(src, dst, tmp, rows, cols, ch, radius) {
      const win = 2 * radius + 1;
      const invWin = 1 / win;
      // вздовж рядків (axis = 0)
      const prefR = new Float32Array(rows + 1);
      for (let c = 0; c < cols; c++) {
        for (let k = 0; k < ch; k++) {
          prefR[0] = 0;
          for (let r = 0; r < rows; r++) prefR[r + 1] = prefR[r] + src[(r * cols + c) * ch + k];
          for (let r = 0; r < rows; r++) {
            const lo = r - radius > 0 ? r - radius : 0;
            const hi = r + radius + 1 < rows ? r + radius + 1 : rows;
            tmp[(r * cols + c) * ch + k] = (prefR[hi] - prefR[lo]) * invWin;
          }
        }
      }
      // вздовж стовпців (axis = 1)
      const prefC = new Float32Array(cols + 1);
      for (let r = 0; r < rows; r++) {
        const rowBase = r * cols;
        for (let k = 0; k < ch; k++) {
          prefC[0] = 0;
          for (let c = 0; c < cols; c++) prefC[c + 1] = prefC[c] + tmp[(rowBase + c) * ch + k];
          for (let c = 0; c < cols; c++) {
            const lo = c - radius > 0 ? c - radius : 0;
            const hi = c + radius + 1 < cols ? c + radius + 1 : cols;
            dst[(rowBase + c) * ch + k] = (prefC[hi] - prefC[lo]) * invWin;
          }
        }
      }
    }

    function softGlow(data, rows, cols, ch, radius) {
      const a = new Float32Array(data);
      const b = new Float32Array(data.length);
      const t = new Float32Array(data.length);
      boxBlurGrid(a, b, t, rows, cols, ch, radius);
      boxBlurGrid(b, a, t, rows, cols, ch, radius);
      return a;
    }

    function percentileOf(arr, p) {
      const sorted = Float32Array.from(arr);
      sorted.sort();
      const idx = Math.min(sorted.length - 1, Math.max(0, (sorted.length - 1) * p));
      const lo = Math.floor(idx), hi = Math.ceil(idx);
      return sorted[lo] + (sorted[hi] - sorted[lo]) * (idx - lo);
    }

    function interp1(x, knots, ys) {
      if (x <= knots[0]) return ys[0];
      const last = knots.length - 1;
      if (x >= knots[last]) return ys[last];
      for (let i = 0; i < last; i++) {
        if (x <= knots[i + 1]) {
          const t = (x - knots[i]) / (knots[i + 1] - knots[i]);
          return ys[i] + (ys[i + 1] - ys[i]) * t;
        }
      }
      return ys[last];
    }

    function mix3(a, b, t) {
      return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
    }

    function petalColor(s, v) {
      const a = Math.abs(v);
      const deep = Math.exp(-Math.pow((a - 0.45) / 0.26, 2)) * smoothstep(0.12, 0.45, s) * smoothstep(1.0, 0.65, s);
      let c = mix3(PETAL_PINK, PETAL_DEEP, 0.75 * deep);
      const midrib = Math.exp(-Math.pow(v / 0.07, 2)) * smoothstep(0.95, 0.30, s);
      const throat = smoothstep(0.30, 0.04, s);
      const rim = Math.max(smoothstep(0.93, 1.0, a), smoothstep(0.96, 1.0, s));
      const vein = Math.pow(0.5 + 0.5 * Math.cos(Math.PI * VEINS * v + 2.5 * s * Math.sign(v)), 12)
        * smoothstep(0.08, 0.30, s) * smoothstep(0.98, 0.70, s);
      c = mix3(c, PETAL_MIDRIB, Math.max(0.6 * midrib, 0.7 * vein));
      c = mix3(c, PETAL_THROAT, throat);
      c = mix3(c, PETAL_RIM, rim);
      const light = PETAL_LIGHT * (0.75 + 0.5 * smoothstep(0.2, 0.9, a))
        + RIM_LIGHT * rim + MIDRIB_LIGHT * midrib + THROAT_LIGHT * throat + VEIN_LIGHT * vein;
      return [c[0] * light, c[1] * light, c[2] * light];
    }

    function concatF32(list) {
      let total = 0;
      for (const a of list) total += a.length;
      const out = new Float32Array(total);
      let off = 0;
      for (const a of list) { out.set(a, off); off += a.length; }
      return out;
    }

    // ======= КЛАСИ СЦЕНИ =======
    const LILY_CURVE_STEPS = 240;
    const LILY_CURVES = (() => {
      const len = LILY_CURVE_STEPS + 1;
      const knots = [0, 0.2, 0.4, 0.6, 0.8, 1.0];
      const sin = new Float32Array(2 * len), cos = new Float32Array(2 * len);
      const r = new Float32Array(2 * len), h = new Float32Array(2 * len);
      const step = 1.0 / LILY_CURVE_STEPS;
      for (let k = 0; k < 2; k++) {
        let rAcc = 0.05, hAcc = 0.0;
        for (let i = 0; i <= LILY_CURVE_STEPS; i++) {
          const s = i / LILY_CURVE_STEPS;
          const th = radians(interp1(s, knots, PETAL_PROFILE[k]));
          const si = Math.sin(th), co = Math.cos(th);
          rAcc += si * step;
          hAcc += co * step;
          const idx = k * len + i;
          sin[idx] = si; cos[idx] = co; r[idx] = rAcc; h[idx] = hAcc;
        }
      }
      return { sin, cos, r, h, len };
    })();

    function buildLily(spec, rng, detail) {
      const [x, y, z, axis, size, spin, nod, shine, glow, antherIdx, stamenAxis] = spec;
      const nU = Math.max(16, Math.round(PETAL_STEPS[0] * detail));
      const nV = Math.max(16, Math.round(PETAL_STEPS[1] * detail));
      const nPetal = nU * nV;
      const nTotal = 6 * nPetal;

      const center = world(x, y, z);
      const frame = flowerFrame(axis, radians(spin));
      const lean = rng.uniform(0, TAU);
      const nodMat = rotation([Math.cos(lean), 0, Math.sin(lean)], radians(nod));

      const localPos = new Float32Array(nTotal * 3);
      const color = new Float32Array(nTotal * 3);
      const area = new Float32Array(nTotal);

      for (let k = 0; k < 6; k++) {
        const kind = k % 2;
        const width = kind ? SEPAL_WIDTH : PETAL_WIDTH;
        const wavePhase = rng.uniform(0, TAU);
        const phi = TAU * k / 6 + rng.uniform(-0.06, 0.06);
        const cPhi = Math.cos(phi), sPhi = Math.sin(phi);
        const grid = new Float32Array(nPetal * 3);

        for (let iu = 0; iu < nU; iu++) {
          const s = iu / (nU - 1);
          const stepKey = kind * LILY_CURVES.len + Math.round(s * LILY_CURVE_STEPS);
          const cSin = LILY_CURVES.sin[stepKey], cCos = LILY_CURVES.cos[stepKey];
          const cR = LILY_CURVES.r[stepKey], cH = LILY_CURVES.h[stepKey];
          const shape = Math.pow(Math.max(Math.sin(Math.PI * Math.pow(0.07 + 0.93 * s, 0.95)), 0), 0.80);

          for (let iv = 0; iv < nV; iv++) {
            const v = (iv / (nV - 1)) * 2 - 1;
            const wave = 17 * s + wavePhase + 1.2 * Math.sign(v);
            let lift = (PETAL_CUP * v * v - 0.055 * Math.exp(-Math.pow(v / 0.16, 2))) * shape * width / 0.29;
            lift += PETAL_RUFFLE * Math.sin(wave) * Math.pow(Math.abs(v), 2.5) * shape;

            const shimmer = fbm(s * 5.0 + 3.1 * k, v * 2.2 + 7.0 * k, 3, 50 + k);
            const caustic = 1 + CAUSTIC * Math.pow(0.5 + 0.5 * Math.cos(TAU * 4 * shimmer - CAUSTIC_ANGLE), CAUSTIC_SHARPNESS);
            const col = petalColor(s, v);

            const radial = cR - lift * cCos;
            const height = cH + lift * cSin;
            const across = v * shape * width * PETAL_SPREAD;

            const pIdx = iu * nV + iv;
            const lx = (radial * cPhi - across * sPhi) * size;
            const ly = height * size;
            const lz = (radial * sPhi + across * cPhi) * size;
            grid[pIdx * 3] = lx; grid[pIdx * 3 + 1] = ly; grid[pIdx * 3 + 2] = lz;

            const gIdx = k * nPetal + pIdx;
            localPos[gIdx * 3] = lx; localPos[gIdx * 3 + 1] = ly; localPos[gIdx * 3 + 2] = lz;
            color[gIdx * 3]     = col[0] * caustic;
            color[gIdx * 3 + 1] = col[1] * caustic;
            color[gIdx * 3 + 2] = col[2] * caustic;
          }
        }
        area.set(sheetArea(grid, nU, nV), k * nPetal);
      }

      // Тичинки та маточка
      const up = norm3(...matVec3(frame, stamenAxis[0], stamenAxis[1], stamenAxis[2]));
      const side = norm3(...cross3(up[0], up[1], up[2], 0, 0, 1));
      const ahead = cross3(up[0], up[1], up[2], side[0], side[1], side[2]);

      const linePosArr = [], lineColArr = [];
      const anthPosArr = [], anthNrmArr = [], anthKindArr = [];

      for (let k = 0; k < 7; k++) {
        const pistil = k === 6;
        const ang = TAU * (k + 0.5) / 6 + rng.uniform(-0.15, 0.15);
        const ca = Math.cos(ang), sa = Math.sin(ang);
        const out = [ca * side[0] + sa * ahead[0], ca * side[1] + sa * ahead[1], ca * side[2] + sa * ahead[2]];
        const reach = pistil ? PISTIL_REACH : FILAMENT_REACH * rng.uniform(0.92, 1.05);
        const spread = pistil ? 0.10 : FILAMENT_SPREAD * rng.uniform(0.85, 1.1);
        const path = bezier([
          [up[0] * 0.05, up[1] * 0.05, up[2] * 0.05],
          [up[0] * reach * 0.4 + out[0] * 0.17 * spread, up[1] * reach * 0.4 + out[1] * 0.17 * spread, up[2] * reach * 0.4 + out[2] * 0.17 * spread],
          [up[0] * reach * 0.8 + out[0] * 0.38 * spread, up[1] * reach * 0.8 + out[1] * 0.38 * spread, up[2] * reach * 0.8 + out[2] * 0.38 * spread],
          [up[0] * reach + out[0] * spread, up[1] * reach + out[1] * spread, up[2] * reach + out[2] * spread]
        ], 48);

        const rads = new Float32Array(48);
        const r0 = pistil ? 0.016 : 0.012, r1 = pistil ? 0.022 : 0.008;
        for (let i = 0; i < 48; i++) rads[i] = r0 + (r1 - r0) * (i / 47);

        const tb = tube(path, 48, rads, 10);
        const baseC = pistil ? PISTIL_COLOR : FILAMENT_COLOR;
        const lCol = new Float32Array(tb.area.length * 3);
        const scaleF = FILAMENT_LIGHT * size * size;
        for (let i = 0; i < tb.area.length; i++) {
          const w = tb.area[i] * scaleF;
          lCol[i * 3] = baseC[0] * w; lCol[i * 3 + 1] = baseC[1] * w; lCol[i * 3 + 2] = baseC[2] * w;
        }
        linePosArr.push(tb.pos);
        lineColArr.push(lCol);

        // Серцевина лінії для сортування з пиляками
        const tailLen = 44;
        const tailPos = path.slice(4 * 3);
        const tailNrm = new Float32Array(tailLen * 3);
        const tailKind = new Uint8Array(tailLen).fill(pistil ? PISTIL_M : FILAMENT_M);
        anthPosArr.push(tailPos); anthNrmArr.push(tailNrm); anthKindArr.push(tailKind);

        const tip = [path[47 * 3], path[47 * 3 + 1], path[47 * 3 + 2]];
        if (pistil) {
          const nBall = 700;
          const bPos = new Float32Array(nBall * 3);
          const bNrm = new Float32Array(nBall * 3);
          for (let i = 0; i < nBall; i++) {
            const [bx, by, bz] = norm3(rng.normal(), rng.normal(), rng.normal());
            const lobes = 1.0 + 0.22 * Math.cos(3 * Math.atan2(bz, bx));
            bNrm[i * 3] = bx; bNrm[i * 3 + 1] = by; bNrm[i * 3 + 2] = bz;
            bPos[i * 3]     = tip[0] + bx * 0.040 * lobes;
            bPos[i * 3 + 1] = tip[1] + by * 0.026 * lobes;
            bPos[i * 3 + 2] = tip[2] + bz * 0.040 * lobes;
          }
          anthPosArr.push(bPos); anthNrmArr.push(bNrm); anthKindArr.push(new Uint8Array(nBall).fill(STIGMA_M));
        } else {
          const tang = norm3(tip[0] - path[42 * 3], tip[1] - path[42 * 3 + 1], tip[2] - path[42 * 3 + 2]);
          const bar = new Float32Array(18 * 3);
          const barR = new Float32Array(18);
          for (let i = 0; i < 18; i++) {
            const al = -1 + (2 * i) / 17;
            bar[i * 3]     = tip[0] + 0.5 * ANTHER_LENGTH * al * tang[0] + 0.015 * al * al * out[0];
            bar[i * 3 + 1] = tip[1] + 0.5 * ANTHER_LENGTH * al * tang[1] + 0.015 * al * al * out[1];
            bar[i * 3 + 2] = tip[2] + 0.5 * ANTHER_LENGTH * al * tang[2] + 0.015 * al * al * out[2];
            barR[i] = ANTHER_RADIUS * Math.sqrt(clamp(1.15 - al * al, 0, 1));
          }
          const atb = tube(bar, 18, barR, 12);
          anthPosArr.push(atb.pos); anthNrmArr.push(atb.nrm);
          anthKindArr.push(new Uint8Array(atb.area.length).fill(ANTHER_M));
        }
      }

      let totalAK = 0;
      for (const a of anthKindArr) totalAK += a.length;
      const antherKind = new Uint8Array(totalAK);
      let akOff = 0;
      for (const a of anthKindArr) { antherKind.set(a, akOff); akOff += a.length; }

      return {
        center, frame, nodMat, size, shine, glow,
        antherColors: ANTHER_COLORS[antherIdx],
        localPos, color, area, nTotal,
        linePos: concatF32(linePosArr),
        lineColor: concatF32(lineColArr),
        antherPos: concatF32(anthPosArr),
        antherNrm: concatF32(anthNrmArr),
        antherKind
      };
    }

    function buildBud(rng, detail) {
      const base = world(...BUD_BASE);
      const frame = flowerFrame(BUD_AXIS, 0);
      const lean = rng.uniform(0, TAU);
      const nodMat = rotation([Math.cos(lean), 0, Math.sin(lean)], radians(BUD_NOD));
      const nS = Math.round(130 * detail), nA = Math.round(110 * detail);
      const pos = new Float32Array(nS * nA * 3);
      const color = new Float32Array(nS * nA * 3);
      const twRad = radians(BUD_TWIST);

      for (let i = 0; i < nS; i++) {
        const s = i / (nS - 1);
        const sinTerm = Math.pow(Math.max(Math.sin(Math.PI * Math.pow(s, 1.6)), 0), 0.7);
        const cPink = mix3(BUD_DEEP, BUD_PINK, smoothstep(0.25, 0.85, s));
        const tipMix = smoothstep(0.88, 1.0, s);
        const baseMix = smoothstep(0.14, 0.03, s);
        const tipLight = 0.8 * smoothstep(0.86, 1.0, s);

        for (let j = 0; j < nA; j++) {
          const a = (TAU * j) / nA;
          const twist = a + twRad * s;
          const lobes = 1 + 0.08 * Math.cos(3 * twist);
          const r = BUD_RADIUS * Math.max(sinTerm * lobes, 0.14 * (1 - s));
          const lx = r * Math.cos(a), ly = s * BUD_LENGTH, lz = r * Math.sin(a);
          // row @ frame
          const idx = (i * nA + j) * 3;
          pos[idx]     = lx * frame[0] + ly * frame[3] + lz * frame[6];
          pos[idx + 1] = lx * frame[1] + ly * frame[4] + lz * frame[7];
          pos[idx + 2] = lx * frame[2] + ly * frame[5] + lz * frame[8];

          const seam = Math.exp(-(1 + Math.cos(3 * twist)) / 0.05);
          let col = mix3(cPink, PETAL_RIM, Math.max(seam, tipMix));
          col = mix3(col, STEM_COLOR, baseMix);
          const light = BUD_LIGHT * (1 + SEAM_LIGHT * seam + tipLight);
          color[idx] = col[0] * light; color[idx + 1] = col[1] * light; color[idx + 2] = col[2] * light;
        }
      }
      const area = sheetArea(pos, nS, nA);
      return { base, nodMat, pos, color, area };
    }

    function buildGreenery(rng, detail) {
      const posArr = [], colArr = [], areaArr = [];
      // Стебла
      for (const [pts, radius] of STEMS) {
        const n = Math.round(220 * detail);
        const around = Math.max(10, Math.round(22 * detail));
        const path = bezier(pts.map(p => world(p[0], p[1], STEM_DEPTH)), n);
        const tb = tube(path, n, new Float32Array(n).fill(radius), around);
        const col = new Float32Array(tb.area.length * 3);
        for (let i = 0; i < tb.area.length; i++) {
          col[i * 3] = STEM_COLOR[0] * STEM_LIGHT;
          col[i * 3 + 1] = STEM_COLOR[1] * STEM_LIGHT;
          col[i * 3 + 2] = STEM_COLOR[2] * STEM_LIGHT;
        }
        posArr.push(tb.pos); colArr.push(col); areaArr.push(tb.area);
      }
      // Листя
      for (const [pts, width, twist, depth] of LEAVES) {
        const n = Math.round(140 * detail), m = Math.max(8, Math.round(16 * detail));
        const path = bezier(pts.map(p => world(p[0], p[1], depth)), n);
        const grad = pathGradient(path, n);
        const grid = new Float32Array(n * m * 3);
        const col = new Float32Array(n * m * 3);
        const twRad = radians(twist);
        for (let i = 0; i < n; i++) {
          const s = i / (n - 1);
          const [tx, ty, tz] = norm3(grad[i * 3], grad[i * 3 + 1], grad[i * 3 + 2]);
          const [s0x, s0y, s0z] = norm3(...cross3(tx, ty, tz, 0, 0, 1));
          const [n0x, n0y, n0z] = cross3(tx, ty, tz, s0x, s0y, s0z);
          const ct = Math.cos(twRad * s), st = Math.sin(twRad * s);
          const sx = ct * s0x + st * n0x, sy = ct * s0y + st * n0y, sz = ct * s0z + st * n0z;
          const nx = ct * n0x - st * s0x, ny = ct * n0y - st * s0y, nz = ct * n0z - st * s0z;
          const half = width * Math.pow(Math.max(Math.sin(Math.PI * Math.pow(s, 0.8)), 0), 0.7);
          const px = path[i * 3], py = path[i * 3 + 1], pz = path[i * 3 + 2];
          for (let j = 0; j < m; j++) {
            const v = (j / (m - 1)) * 2 - 1;
            const across = v * half;
            const fold = LEAF_FOLD * Math.abs(across);
            const idx = (i * m + j) * 3;
            grid[idx]     = px + across * sx + fold * nx;
            grid[idx + 1] = py + across * sy + fold * ny;
            grid[idx + 2] = pz + across * sz + fold * nz;
            const rim = smoothstep(0.70, 1.0, Math.abs(v));
            const mid = Math.exp(-Math.pow(v / 0.12, 2));
            const c = mix3(LEAF_COLOR, LEAF_RIM, rim);
            const lt = LEAF_LIGHT * (1 + 1.6 * rim + 0.6 * mid);
            col[idx] = c[0] * lt; col[idx + 1] = c[1] * lt; col[idx + 2] = c[2] * lt;
          }
        }
        posArr.push(grid); colArr.push(col); areaArr.push(sheetArea(grid, n, m));
      }
      // Декоративні світлові волокна
      for (let i = 0; i < FIBERS; i++) {
        const n = Math.round(260 * detail);
        const tgt = FIBER_TARGETS[i % FIBER_TARGETS.length];
        const target = [tgt[0] + rng.normal(0, 0.035), tgt[1] + rng.normal(0, 0.035)];
        const root = [FIBER_ROOT[0] + rng.normal(0, 0.018), FIBER_ROOT[1]];
        const lift = [rng.normal(0, 0.05), -rng.uniform(0.25, 0.5)];
        const bend = [rng.normal(0, 0.10), rng.uniform(0.08, 0.3)];
        const depth = rng.uniform(-0.06, 0.06);
        const path = bezier([
          world(root[0], root[1], depth),
          world(root[0] + lift[0], root[1] + lift[1], depth),
          world(target[0] + bend[0], target[1] + bend[1], depth),
          world(target[0], target[1], depth)
        ], n);
        const grad = pathGradient(path, n);
        const waveAmp = rng.uniform(0.008, 0.035);
        const waveFreq = rng.uniform(1.0, 2.6);
        const wavePh = rng.uniform(0, TAU);
        const strBase = FIBER_LIGHT * Math.pow(rng.uniform(0.15, 1.0), 1.6);
        const baseC = FIBER_COLORS[rng.choiceProb(FIBER_CHANCE)];
        rng.random(); rng.random();

        const col = new Float32Array(n * 3);
        const ar = new Float32Array(n);
        for (let j = 0; j < n; j++) {
          const u = j / (n - 1);
          const [tx, ty] = norm3(grad[j * 3], grad[j * 3 + 1], grad[j * 3 + 2]);
          const wv = waveAmp * Math.sin(TAU * waveFreq * u + wavePh) * Math.sin(Math.PI * u);
          path[j * 3]     += -ty * wv;
          path[j * 3 + 1] +=  tx * wv;
          const st = strBase * smoothstep(1.0, 0.75, u) * smoothstep(0.0, 0.1, u);
          col[j * 3] = baseC[0] * st; col[j * 3 + 1] = baseC[1] * st; col[j * 3 + 2] = baseC[2] * st;
        }
        const g2 = pathGradient(path, n);
        for (let j = 0; j < n; j++) {
          ar[j] = Math.hypot(g2[j * 3], g2[j * 3 + 1], g2[j * 3 + 2]) * FIBER_WIDTH;
        }
        posArr.push(path); colArr.push(col); areaArr.push(ar);
      }
      return { pos: concatF32(posArr), color: concatF32(colArr), area: concatF32(areaArr) };
    }

    function computeSmoke(rows, cols, unitX, unitY, aura) {
      const out = new Float32Array(rows * cols * 3);
      const ca = Math.cos(SMOKE_ANGLE), sa = Math.sin(SMOKE_ANGLE);
      const copR = SMOKE_COPPER[0] / 255, copG = SMOKE_COPPER[1] / 255, copB = SMOKE_COPPER[2] / 255;
      const rosR = SMOKE_ROSE[0] / 255,   rosG = SMOKE_ROSE[1] / 255,   rosB = SMOKE_ROSE[2] / 255;
      const crR = SMOKE_CREST[0] / 255,   crG = SMOKE_CREST[1] / 255,   crB = SMOKE_CREST[2] / 255;

      for (let r = 0; r < rows; r++) {
        const y = (r + 0.5) * unitY;
        const envBot = smoothstep(1.95, 1.40, y);
        const envTop = SMOKE_TOP * smoothstep(0.50, 0.0, y);
        for (let c = 0; c < cols; c++) {
          const x = (c + 0.5) * unitX;
          const idx = r * cols + c;
          const w1 = fbm(x * 1.6, y * 1.6, 4, 21);
          const w2 = fbm(x * 1.6 + 5.2, y * 1.6 + 1.3, 4, 23);
          const n0 = fbm(x * 1.8 + 1.4 * w1, y * 0.7 + 1.2 * w2, 5, 25);
          const n1 = fbm(x * 2.4 + 1.6 * w2, y * 0.55 - 0.8 * w1, 4, 29);
          const q1 = fbm(x * 2.0, y * 2.0, 3, 31) - 0.5;
          const q2 = fbm(x * 2.0 + 3.3, y * 2.0, 3, 37) - 0.5;
          const r0 = fbm(x * 3.0 + 2.0 * w2, y * 2.4, 3, 45);
          const r1 = fbm(x * 3.6, y * 3.0 + 2.0 * w1, 3, 47);
          const density = smoothstep(SMOKE_COVER[0], SMOKE_COVER[1], fbm(x * 1.1 + 0.6 * w1, y * 0.8, 4, 41));
          const envelope = SMOKE_AURA * Math.pow(aura[idx], 0.8) * envBot + envTop;
          const tint = smoothstep(0.35, 0.65, fbm(x * 2.0 + 9.0, y * 2.0, 3, 43));

          const cR = copR + (rosR - copR) * tint;
          const cG = copG + (rosG - copG) * tint;
          const cB = copB + (rosB - copB) * tint;

          const a = TAU * SMOKE_LINES[0] * n0 + 1.2 * (q1 * ca + q2 * sa) - SMOKE_ANGLE;
          const b = TAU * SMOKE_LINES[1] * n1 + 0.8 * (q2 * ca - q1 * sa) - 2 * SMOKE_ANGLE;
          const gateA = smoothstep(0.25, 0.95, 0.5 + 0.5 * Math.cos(TAU * 2 * r0 + SMOKE_ANGLE));
          const gateB = smoothstep(0.25, 0.95, 0.5 + 0.5 * Math.cos(TAU * 2 * r1 - SMOKE_ANGLE));
          const wave = 0.5 + 0.5 * Math.cos(a);
          const veil = (0.5 + 0.5 * gateA) * smoothstep(0.50, 0.95, wave);
          const edge = (0.3 + 0.7 * gateA) * Math.exp(-Math.pow((wave - 0.55) / 0.07, 2));
          const wisp = (0.2 + 0.8 * veil) * gateB * Math.pow(0.5 + 0.5 * Math.cos(b), SMOKE_SHARPNESS);
          const strength = SMOKE_LIGHT * density * envelope * (SMOKE_VEIL * veil + SMOKE_EDGE * edge + SMOKE_WISP * wisp + SMOKE_HAZE);
          const crestW = Math.min(0.8 * (edge + wisp), 0.6);

          out[idx * 3]     = (cR + (crR - cR) * crestW) * strength;
          out[idx * 3 + 1] = (cG + (crG - cG) * crestW) * strength;
          out[idx * 3 + 2] = (cB + (crB - cB) * crestW) * strength;
        }
      }
      return out;
    }

    function buildAndDraw() {
      const canvas = document.getElementById("scene");
      const ctx = canvas.getContext("2d", { alpha: false });
      canvas.width = WIDTH;
      canvas.height = HEIGHT;

      // Підбір точних розмірів комірки для сітки символів (216 × 240 на 1080×1920)
      const cellW = 5;
      const cellH = Math.max(1, Math.round(CHAR_SIZE * LINE_HEIGHT)); // 8
      const cols = Math.floor(WIDTH / cellW);
      const rows = Math.floor(HEIGHT / cellH);
      const count = cols * rows;
      const gridW = cols * cellW, gridH = rows * cellH;
      const unitX = cellW / WIDTH, unitY = cellH / WIDTH;
      const cellArea = unitX * unitY * VIEW_WIDTH * VIEW_WIDTH;

      const rng = createRNG(SEED);
      const detail = clamp(Math.sqrt(DETAIL_CELL / cellArea), 0.45, 1.5);
      const lilies = LILIES.map(spec => buildLily(spec, rng, detail));
      const bud = buildBud(rng, detail);
      const green = buildGreenery(rng, detail);
      const pivot = world(...FIBER_ROOT);

      const cellOf = (x, y) => {
        const c = Math.floor((0.5 + x / VIEW_WIDTH) / unitX);
        const r = Math.floor((HALF - y / VIEW_WIDTH) / unitY);
        if (c < 0 || c >= cols || r < 0 || r >= rows) return -1;
        return r * cols + c;
      };

      // Аура навколо букета для диму
      const auraRaw = new Float32Array(count);
      for (const lily of lilies) {
        const F = lily.frame, C = lily.center;
        for (let i = 0; i < lily.nTotal; i++) {
          const lx = lily.localPos[i * 3], ly = lily.localPos[i * 3 + 1], lz = lily.localPos[i * 3 + 2];
          const wx = lx * F[0] + ly * F[3] + lz * F[6] + C[0];
          const wy = lx * F[1] + ly * F[4] + lz * F[7] + C[1];
          const cell = cellOf(wx, wy);
          if (cell >= 0) auraRaw[cell] += lily.area[i];
        }
      }
      for (let i = 0; i < bud.area.length; i++) {
        const cell = cellOf(bud.pos[i * 3] + bud.base[0], bud.pos[i * 3 + 1] + bud.base[1]);
        if (cell >= 0) auraRaw[cell] += bud.area[i];
      }
      const auraBlur = softGlow(auraRaw, rows, cols, 1, Math.max(2, Math.round(SMOKE_REACH / unitX)));
      const auraP = Math.max(percentileOf(auraBlur, 0.995), 1e-9);
      for (let i = 0; i < count; i++) auraBlur[i] = Math.sqrt(clamp(auraBlur[i] / auraP, 0, 1));

      const smokeData = computeSmoke(rows, cols, unitX, unitY, auraBlur);

      // Підготовка перетворень сцени
      const turn = matMul3(rotation([0, 0, 1], radians(ROLL)), rotation([0, 1, 0], radians(SWAY)));
      const turnT = matT3(turn);

      const light = new Float32Array(smokeData);
      const groups = new Float32Array(4 * count);
      for (let i = 0; i < count; i++) {
        groups[i] = smokeData[i * 3] * LUMA0 + smokeData[i * 3 + 1] * LUMA1 + smokeData[i * 3 + 2] * LUMA2;
      }

      const splat = (wx, wy, pr, pg, pb, groupIdx) => {
        const cell = cellOf(wx, wy);
        if (cell < 0) return;
        light[cell * 3]     += pr;
        light[cell * 3 + 1] += pg;
        light[cell * 3 + 2] += pb;
        groups[groupIdx * count + cell] += pr * LUMA0 + pg * LUMA1 + pb * LUMA2;
      };

      // 1. Зелень
      const invCellArea = 1 / cellArea;
      for (let i = 0; i < green.area.length; i++) {
        const rx = green.pos[i * 3] - pivot[0], ry = green.pos[i * 3 + 1] - pivot[1], rz = green.pos[i * 3 + 2] - pivot[2];
        const wx = rx * turnT[0] + ry * turnT[3] + rz * turnT[6] + pivot[0];
        const wy = rx * turnT[1] + ry * turnT[4] + rz * turnT[7] + pivot[1];
        const f = green.area[i] * invCellArea;
        splat(wx, wy, green.color[i * 3] * f, green.color[i * 3 + 1] * f, green.color[i * 3 + 2] * f, GREEN_M);
      }

      // 2. Бутон
      const budM = matMul3(matT3(bud.nodMat), turnT);
      const bdx = bud.base[0] - pivot[0], bdy = bud.base[1] - pivot[1], bdz = bud.base[2] - pivot[2];
      const budOrig = [
        bdx * turnT[0] + bdy * turnT[3] + bdz * turnT[6] + pivot[0],
        bdx * turnT[1] + bdy * turnT[4] + bdz * turnT[7] + pivot[1],
        bdx * turnT[2] + bdy * turnT[5] + bdz * turnT[8] + pivot[2]
      ];
      for (let i = 0; i < bud.area.length; i++) {
        const px = bud.pos[i * 3], py = bud.pos[i * 3 + 1], pz = bud.pos[i * 3 + 2];
        const wx = px * budM[0] + py * budM[3] + pz * budM[6] + budOrig[0];
        const wy = px * budM[1] + py * budM[4] + pz * budM[7] + budOrig[1];
        const f = bud.area[i] * invCellArea * BUD_GLOW;
        splat(wx, wy, bud.color[i * 3] * f, bud.color[i * 3 + 1] * f, bud.color[i * 3 + 2] * f, PETAL_M);
      }

      // 3. Обидві лілії + підготовка іскор та пиляків
      const opaqueList = [];
      const twinklePts = [];

      // Генерація випадкових іскор на пелюстках
      const sparkIndices = [];
      for (let s = 0; s < SPARKLES; s++) {
        const row = [];
        for (let li = 0; li < lilies.length; li++) row.push(Math.floor(rng.random() * lilies[li].nTotal));
        sparkIndices.push(row);
      }
      const sparkChoices = lilies.map((_, li) => {
        const list = [];
        for (let s = 0; s < SPARKLES; s++) if (rng.random() < (li === 0 ? 1.0 : 0.5)) list.push(s);
        return list;
      });
      const sparkLights = new Float32Array(SPARKLES);
      for (let s = 0; s < SPARKLES; s++) sparkLights[s] = smoothstep(0.6, 1.0, 0.5 + 0.5 * Math.sin(rng.uniform(0, TAU)));

      const dustRng = createRNG(SEED + 7);
      const glitterHomes = lilies.map(l => l.center).concat([bud.base]);
      const glitterPos = new Float32Array(GLITTER * 3);
      const glitterLights = new Float32Array(GLITTER);
      for (let i = 0; i < GLITTER; i++) {
        const hm = glitterHomes[dustRng.integers(0, glitterHomes.length)];
        glitterPos[i * 3]     = hm[0] + dustRng.normal(0, GLITTER_SPREAD) * 1.0;
        glitterPos[i * 3 + 1] = hm[1] + dustRng.normal(0, GLITTER_SPREAD) * 1.2;
        glitterPos[i * 3 + 2] = hm[2] + dustRng.normal(0, GLITTER_SPREAD) * 0.3;
        glitterLights[i] = smoothstep(0.55, 1.0, 0.5 + 0.5 * Math.sin(dustRng.uniform(0, TAU)));
      }

      const sparksToDraw = [];
      for (let li = 0; li < lilies.length; li++) {
        const lily = lilies[li];
        const M = matMul3(matMul3(lily.frame, matT3(lily.nodMat)), turnT);
        const cdx = lily.center[0] - pivot[0], cdy = lily.center[1] - pivot[1], cdz = lily.center[2] - pivot[2];
        const orig = [
          cdx * turnT[0] + cdy * turnT[3] + cdz * turnT[6] + pivot[0],
          cdx * turnT[1] + cdy * turnT[4] + cdz * turnT[7] + pivot[1],
          cdx * turnT[2] + cdy * turnT[5] + cdz * turnT[8] + pivot[2]
        ];
        const worldPos = new Float32Array(lily.nTotal * 3);
        for (let i = 0; i < lily.nTotal; i++) {
          const lx = lily.localPos[i * 3], ly = lily.localPos[i * 3 + 1], lz = lily.localPos[i * 3 + 2];
          const wx = lx * M[0] + ly * M[3] + lz * M[6] + orig[0];
          const wy = lx * M[1] + ly * M[4] + lz * M[7] + orig[1];
          const wz = lx * M[2] + ly * M[5] + lz * M[8] + orig[2];
          worldPos[i * 3] = wx; worldPos[i * 3 + 1] = wy; worldPos[i * 3 + 2] = wz;
          const f = lily.area[i] * invCellArea * lily.shine;
          splat(wx, wy, lily.color[i * 3] * f, lily.color[i * 3 + 1] * f, lily.color[i * 3 + 2] * f, PETAL_M);
        }
        const scale = STAMEN_SCALE * lily.size;
        const nLines = lily.lineColor.length / 3;
        for (let i = 0; i < nLines; i++) {
          const lx = lily.linePos[i * 3] * scale, ly = lily.linePos[i * 3 + 1] * scale, lz = lily.linePos[i * 3 + 2] * scale;
          const wx = lx * M[0] + ly * M[3] + lz * M[6] + orig[0];
          const wy = lx * M[1] + ly * M[4] + lz * M[7] + orig[1];
          const f = invCellArea * lily.glow;
          splat(wx, wy, lily.lineColor[i * 3] * f, lily.lineColor[i * 3 + 1] * f, lily.lineColor[i * 3 + 2] * f, FILAMENT_M);
        }
        // Збереження іскор для цієї лілії
        for (const s of sparkChoices[li]) {
          const idx = sparkIndices[s][li];
          sparksToDraw.push([worldPos[idx * 3], worldPos[idx * 3 + 1], sparkLights[s]]);
        }
        // Пиляки / приймочка
        const nAnt = lily.antherKind.length;
        const [dark, bright] = lily.antherColors;
        const entries = [];
        for (let i = 0; i < nAnt; i++) {
          const lx = lily.antherPos[i * 3] * scale, ly = lily.antherPos[i * 3 + 1] * scale, lz = lily.antherPos[i * 3 + 2] * scale;
          const wx = lx * M[0] + ly * M[3] + lz * M[6] + orig[0];
          const wy = lx * M[1] + ly * M[4] + lz * M[7] + orig[1];
          const wz = lx * M[2] + ly * M[5] + lz * M[8] + orig[2];
          const cell = cellOf(wx, wy);
          if (cell < 0) continue;
          const n0 = lily.antherNrm[i * 3], n1 = lily.antherNrm[i * 3 + 1], n2 = lily.antherNrm[i * 3 + 2];
          const wnx = n0 * M[0] + n1 * M[3] + n2 * M[6];
          const wny = n0 * M[1] + n1 * M[4] + n2 * M[7];
          const wnz = n0 * M[2] + n1 * M[5] + n2 * M[8];
          const shade = 0.25 + 0.75 * clamp(wnx * LIGHT_DIR[0] + wny * LIGHT_DIR[1] + wnz * LIGHT_DIR[2], 0, 1);
          const part = lily.antherKind[i];
          let cr, cg, cb;
          if (part === STIGMA_M) {
            const sF = 0.55 + 0.45 * shade;
            cr = STIGMA_COLOR[0] * sF; cg = STIGMA_COLOR[1] * sF; cb = STIGMA_COLOR[2] * sF;
          } else if (part === FILAMENT_M) {
            cr = FILAMENT_COLOR[0]; cg = FILAMENT_COLOR[1]; cb = FILAMENT_COLOR[2];
          } else if (part === PISTIL_M) {
            cr = PISTIL_COLOR[0]; cg = PISTIL_COLOR[1]; cb = PISTIL_COLOR[2];
          } else {
            cr = dark[0] + (bright[0] - dark[0]) * shade;
            cg = dark[1] + (bright[1] - dark[1]) * shade;
            cb = dark[2] + (bright[2] - dark[2]) * shade;
          }
          entries.push({ cell, z: wz, r: cr, g: cg, b: cb, part });
        }
        entries.sort((a, b) => a.cell !== b.cell ? a.cell - b.cell : a.z - b.z);
        const counts = [], unique = [];
        for (let i = 0; i < entries.length; ) {
          const c = entries[i].cell;
          let j = i + 1;
          while (j < entries.length && entries[j].cell === c) j++;
          counts.push(j - i);
          unique.push(entries[j - 1]);
          i = j;
        }
        const p70 = counts.length ? Math.max(1.0, percentileOf(new Float32Array(counts), 0.70)) : 1.0;
        for (let i = 0; i < unique.length; i++) {
          const u = unique[i];
          const soft = u.part === ANTHER_M || u.part === STIGMA_M;
          const alpha = soft ? ANTHER_BLEND * clamp(counts[i] / p70, 0.3, 1.0) : 1.0;
          opaqueList.push({ cell: u.cell, r: u.r, g: u.g, b: u.b, part: u.part, alpha });
        }
      }

      // Згладжування + тонмапінг
      const softLight = new Float32Array(light.length);
      const tmpLight = new Float32Array(light.length);
      boxBlurGrid(light, softLight, tmpLight, rows, cols, 3, 1);

      const color = new Float32Array(count * 3);
      const kind = new Uint8Array(count);
      const expK = EXPOSURE / 255.0;

      for (let i = 0; i < count; i++) {
        const lr = light[i * 3]     + SMOOTHING * (softLight[i * 3]     - light[i * 3]);
        const lg = light[i * 3 + 1] + SMOOTHING * (softLight[i * 3 + 1] - light[i * 3 + 1]);
        const lb = light[i * 3 + 2] + SMOOTHING * (softLight[i * 3 + 2] - light[i * 3 + 2]);
        const luma = lr * LUMA0 + lg * LUMA1 + lb * LUMA2;
        const shown = 255.0 * (1.0 - Math.exp(-luma * expK));
        const scale = shown / Math.max(luma, 1e-3);
        const wMix = 0.85 * smoothstep(WHITE_POINT[0], WHITE_POINT[1], luma);
        color[i * 3]     = clamp((lr * scale) + (shown - lr * scale) * wMix, 0, 255);
        color[i * 3 + 1] = clamp((lg * scale) + (shown - lg * scale) * wMix, 0, 255);
        color[i * 3 + 2] = clamp((lb * scale) + (shown - lb * scale) * wMix, 0, 255);

        let best = 0, bestVal = groups[i];
        for (let g = 1; g < 4; g++) {
          const val = groups[g * count + i];
          if (val > bestVal) { bestVal = val; best = g; }
        }
        kind[i] = best;
      }

      // Накладання непрозорих пиляків та маточки
      for (const op of opaqueList) {
        const c = op.cell;
        const under = color[c * 3] * LUMA0 + color[c * 3 + 1] * LUMA1 + color[c * 3 + 2] * LUMA2;
        const sLuma = op.r * LUMA0 + op.g * LUMA1 + op.b * LUMA2;
        const lift = op.part === ANTHER_M ? clamp(ANTHER_LIFT * under / Math.max(sLuma, 1.0), 1.0, 2.2) : 1.0;
        const tr = Math.min(op.r * lift, 255), tg = Math.min(op.g * lift, 255), tb = Math.min(op.b * lift, 255);
        color[c * 3]     += op.alpha * (tr - color[c * 3]);
        color[c * 3 + 1] += op.alpha * (tg - color[c * 3 + 1]);
        color[c * 3 + 2] += op.alpha * (tb - color[c * 3 + 2]);
        if (op.alpha > 0.35) kind[c] = op.part;
      }

      // Зірочки (блискітки)
      const arms = [[0, 0, 1.0]];
      for (const reach of [1, 2]) {
        const w = Math.pow(SPARK_ARM, reach);
        arms.push([reach, 0, w], [-reach, 0, w], [0, reach, w], [0, -reach, w]);
      }
      const drawStar = (wx, wy, lt) => {
        if (lt <= 0.05) return;
        const cell = cellOf(wx, wy);
        if (cell < 0) return;
        const col0 = cell % cols, row0 = (cell / cols) | 0;
        if (lt > 0.35) twinklePts.push({ x: (col0 + 0.5) * cellW, y: (row0 + 0.5) * cellH, base: lt, phase: rng.uniform(0, TAU) });
        for (const [dx, dy, w] of arms) {
          const nc = col0 + dx, nr = row0 + dy;
          if (nc < 0 || nc >= cols || nr < 0 || nr >= rows) continue;
          const t = nr * cols + nc;
          const f = w * lt;
          const sr = SPARK_COLOR[0] * f, sg = SPARK_COLOR[1] * f, sb = SPARK_COLOR[2] * f;
          const sL = sr * LUMA0 + sg * LUMA1 + sb * LUMA2;
          const dL = color[t * 3] * LUMA0 + color[t * 3 + 1] * LUMA1 + color[t * 3 + 2] * LUMA2;
          if (sL > dL) {
            color[t * 3]     = Math.max(color[t * 3], sr);
            color[t * 3 + 1] = Math.max(color[t * 3 + 1], sg);
            color[t * 3 + 2] = Math.max(color[t * 3 + 2], sb);
            kind[t] = SPARK_M;
          }
        }
      };
      for (const [wx, wy, lt] of sparksToDraw) drawStar(wx, wy, lt);
      for (let i = 0; i < GLITTER; i++) drawStar(glitterPos[i * 3], glitterPos[i * 3 + 1], glitterLights[i]);

      // Підготовка емісії для неонового glow
      const emit = new Float32Array(count * 3);
      for (let i = 0; i < count; i++) {
        const cr = color[i * 3], cg = color[i * 3 + 1], cb = color[i * 3 + 2];
        const lNorm = (cr * LUMA0 + cg * LUMA1 + cb * LUMA2) / 255.0;
        const g = KIND_GLOW[kind[i]];
        emit[i * 3]     = (cr + (NEON_GLOW[0] * lNorm - cr) * NEON_SHARE) * g;
        emit[i * 3 + 1] = (cg + (NEON_GLOW[1] * lNorm - cg) * NEON_SHARE) * g;
        emit[i * 3 + 2] = (cb + (NEON_GLOW[2] * lNorm - cb) * NEON_SHARE) * g;
      }

      // Будуємо атлас гліфів
      const customClean = CUSTOM_TEXT;
      const charSet = new Set([" "]);
      if (customClean.length > 0) {
        for (const ch of customClean) charSet.add(ch);
      } else {
        for (const rm of RAMPS) for (const ch of rm) charSet.add(ch);
      }
      const chars = Array.from(charSet);
      const charToIdx = new Map();
      chars.forEach((ch, idx) => charToIdx.set(ch, idx));
      const blankIdx = charToIdx.get(" ");

      const gCvs = document.createElement("canvas");
      gCvs.width = cellW; gCvs.height = cellH;
      const gCtx = gCvs.getContext("2d");
      const atlas = chars.map(ch => {
        const out = new Uint8Array(cellW * cellH);
        if (ch === " ") return out;
        gCtx.fillStyle = "#000";
        gCtx.fillRect(0, 0, cellW, cellH);
        gCtx.fillStyle = "#fff";
        gCtx.font = `700 ${CHAR_SIZE}px ${FONT_STACK}`;
        gCtx.textAlign = "center";
        gCtx.textBaseline = "middle";
        gCtx.fillText(ch, cellW * 0.5, cellH * 0.5 + 0.35);
        const img = gCtx.getImageData(0, 0, cellW, cellH).data;
        for (let p = 0; p < cellW * cellH; p++) {
          const ink = img[p * 4] / 255.0;
          out[p] = Math.round(255 * (CELL_FILL + (1 - CELL_FILL) * ink));
        }
        return out;
      });

      // Маска символів
      const maskCvs = document.createElement("canvas");
      maskCvs.width = gridW; maskCvs.height = gridH;
      const maskCtx = maskCvs.getContext("2d");
      const maskImg = maskCtx.createImageData(gridW, gridH);
      const md = maskImg.data;
      let letters = 0;
      const customLen = customClean.length;

      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          const idx = r * cols + c;
          const cr = clamp(color[idx * 3] * BRIGHTNESS, 0, 255);
          const cg = clamp(color[idx * 3 + 1] * BRIGHTNESS, 0, 255);
          const cb = clamp(color[idx * 3 + 2] * BRIGHTNESS, 0, 255);
          const lt = cr * LUMA0 + cg * LUMA1 + cb * LUMA2;
          let gIdx = blankIdx;
          if (lt >= 7) {
            if (customLen > 0) {
              gIdx = charToIdx.get(customClean[(c + r * 3) % customLen]);
            } else {
              const ramp = RAMPS[kind[idx]];
              const lv = clamp((lt / 255.0) * CHAR_GAIN, 0, 0.999);
              gIdx = charToIdx.get(ramp[Math.floor(lv * ramp.length)]);
            }
          }
          if (gIdx !== blankIdx) {
            letters++;
            const glyph = atlas[gIdx];
            for (let py = 0; py < cellH; py++) {
              const yPix = r * cellH + py;
              for (let px = 0; px < cellW; px++) {
                const a = glyph[py * cellW + px];
                const off = (yPix * gridW + c * cellW + px) * 4;
                md[off]     = (a * cr) >> 8;
                md[off + 1] = (a * cg) >> 8;
                md[off + 2] = (a * cb) >> 8;
                md[off + 3] = 255;
              }
            }
          }
        }
      }
      maskCtx.putImageData(maskImg, 0, 0);

      // Багатошаровий неоновий glow
      const hRows = (rows >> 1), hCols = (cols >> 1);
      const halfEmit = new Float32Array(hRows * hCols * 3);
      for (let r = 0; r < hRows; r++) {
        for (let c = 0; c < hCols; c++) {
          const i0 = ((r * 2) * cols + c * 2) * 3;
          const i1 = i0 + 3;
          const i2 = i0 + cols * 3;
          const i3 = i2 + 3;
          const o = (r * hCols + c) * 3;
          halfEmit[o]     = 0.25 * (emit[i0] + emit[i1] + emit[i2] + emit[i3]);
          halfEmit[o + 1] = 0.25 * (emit[i0 + 1] + emit[i1 + 1] + emit[i2 + 1] + emit[i3 + 1]);
          halfEmit[o + 2] = 0.25 * (emit[i0 + 2] + emit[i1 + 2] + emit[i2 + 2] + emit[i3 + 2]);
        }
      }
      const w1 = softGlow(halfEmit, hRows, hCols, 3, Math.max(1, GLOW_RADII[1] >> 1));
      const w2 = softGlow(halfEmit, hRows, hCols, 3, Math.max(1, GLOW_RADII[2] >> 1));
      const narrow = softGlow(emit, rows, cols, 3, GLOW_RADII[0]);

      const glowCvs = document.createElement("canvas");
      glowCvs.width = cols; glowCvs.height = rows;
      const glowCtx = glowCvs.getContext("2d");
      const glowImg = glowCtx.createImageData(cols, rows);
      const gd = glowImg.data;
      for (let r = 0; r < rows; r++) {
        const hr = Math.min(hRows - 1, r >> 1);
        for (let c = 0; c < cols; c++) {
          const hc = Math.min(hCols - 1, c >> 1);
          const i = (r * cols + c) * 3;
          const h = (hr * hCols + hc) * 3;
          const o = (r * cols + c) * 4;
          gd[o]     = clamp(BACKGROUND[0] + GLOW_GAINS[0] * narrow[i]     + GLOW_GAINS[1] * w1[h]     + GLOW_GAINS[2] * w2[h], 0, 255);
          gd[o + 1] = clamp(BACKGROUND[1] + GLOW_GAINS[0] * narrow[i + 1] + GLOW_GAINS[1] * w1[h + 1] + GLOW_GAINS[2] * w2[h + 1], 0, 255);
          gd[o + 2] = clamp(BACKGROUND[2] + GLOW_GAINS[0] * narrow[i + 2] + GLOW_GAINS[1] * w1[h + 2] + GLOW_GAINS[2] * w2[h + 2], 0, 255);
          gd[o + 3] = 255;
        }
      }
      glowCtx.putImageData(glowImg, 0, 0);

      // Збираємо фінальне статичне полотно
      const baseCvs = document.createElement("canvas");
      baseCvs.width = WIDTH; baseCvs.height = HEIGHT;
      const bCtx = baseCvs.getContext("2d");
      bCtx.fillStyle = `rgb(${BACKGROUND[0]},${BACKGROUND[1]},${BACKGROUND[2]})`;
      bCtx.fillRect(0, 0, WIDTH, HEIGHT);
      bCtx.imageSmoothingEnabled = true;
      bCtx.drawImage(glowCvs, 0, 0, gridW, gridH);
      bCtx.globalCompositeOperation = "lighten";
      bCtx.drawImage(maskCvs, 0, 0);
      bCtx.globalCompositeOperation = "source-over";

      // HUD у нижньому лівому куті
      bCtx.font = `400 ${HUD_SIZE}px ${FONT_STACK}`;
      bCtx.textBaseline = "top";
      bCtx.textAlign = "left";
      const lineH = Math.round(HUD_SIZE * 1.45);
      const hudLines = [
        [HUD_TITLE, HUD_COLOR],
        ["bloom  96%   glow 100%", HUD_DIM],
        [`letters ${letters.toLocaleString("en-US")}`, HUD_DIM]
      ];
      const topY = HEIGHT - HUD_MARGIN - lineH * hudLines.length;
      hudLines.forEach(([txt, col], idx) => {
        const y = topY + idx * lineH;
        bCtx.fillStyle = `rgb(${BACKGROUND[0]},${BACKGROUND[1]},${BACKGROUND[2]})`;
        bCtx.fillText(txt, HUD_MARGIN + 2, y + 2);
        bCtx.fillStyle = col;
        bCtx.fillText(txt, HUD_MARGIN, y);
      });

      ctx.drawImage(baseCvs, 0, 0);
      document.getElementById("loader").classList.add("hidden");
      canvas.classList.add("ready");

      // Делікатне живе мерехтіння іскор поверх готового букета
      if (ANIMATE_SPARKLES && twinklePts.length > 0) {
        const t0 = performance.now();
        const anim = now => {
          const t = (now - t0) * 0.001;
          ctx.globalCompositeOperation = "source-over";
          ctx.drawImage(baseCvs, 0, 0);
          ctx.globalCompositeOperation = "lighter";
          for (let i = 0; i < twinklePts.length; i++) {
            const p = twinklePts[i];
            const w = Math.pow(Math.max(0, 0.5 + 0.5 * Math.sin(t * 2.1 + p.phase)), 4);
            if (w < 0.08) continue;
            const r = 10 + 14 * w * p.base;
            const alpha = (0.36 * w * p.base).toFixed(3);
            ctx.strokeStyle = `rgba(255,235,248,${alpha})`;
            ctx.lineWidth = 1.6;
            ctx.beginPath();
            ctx.moveTo(p.x - r, p.y); ctx.lineTo(p.x + r, p.y);
            ctx.moveTo(p.x, p.y - r); ctx.lineTo(p.x, p.y + r);
            ctx.stroke();
          }
          requestAnimationFrame(anim);
        };
        requestAnimationFrame(anim);
      }
    }

    setTimeout(buildAndDraw, 20);
  </script>
</body>
</html>
