// Particle leg: raw WebGL, no dependencies. Data comes from tools/bones.py.
(() => {
  const canvas = document.querySelector("canvas[data-view]");
  if (!canvas) return;
  const fallback = () => canvas.parentElement.classList.add("still"); // shows the poster image instead
  const gl = canvas.getContext("webgl", { alpha: true, antialias: false, premultipliedAlpha: true });
  if (!gl) return fallback();

  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const VS = `
    attribute vec3 p; attribute vec3 n; attribute float part;
    uniform mat3 rot; uniform vec3 focus; uniform vec2 scale, shift;
    uniform float flex, hip, time, build, size, heat, copy;
    varying vec4 col;
    float hash(vec3 v){ return fract(sin(dot(v, vec3(12.99, 78.23, 37.72))) * 43758.55); }
    vec3 rx(vec3 v, float a){ float c = cos(a), s = sin(a); return vec3(v.x, v.y*c - v.z*s, v.y*s + v.z*c); }
    void main(){
      vec3 q = p / 400., m = n; float h = hash(p), h2 = hash(p.zxy);
      vec3 knee = vec3(0., 2.4, -.8), head = vec3(-.6, 44.5, .8);
      bool shin = part == 1. || part == 2. || part == 5.;
      if (shin)            { q = knee + rx(q - knee, flex);      m = rx(m, flex); }
      else if (part == 3.) { q = knee + rx(q - knee, flex * .6); m = rx(m, flex * .6); }
      else if (part == 4.) { q = head + rx(q - head, hip);       m = rx(m, hip); }

      // each redraw slides the points along the surface: more density, same download
      vec3 rnd = vec3(hash(p + copy), hash(p.zyx + copy), hash(p.yxz + copy)) - .5;
      q += cross(m, rnd) * min(copy, 1.) * .8;

      // about one point in sixteen drifts off the bone as dust
      float dust = step(.94, h2);
      vec3 dir = vec3(h, hash(p.yzx), h2) - .5;
      q += dust * dir * (9. + 5. * sin(time * .25 + h * 40.));
      q += dir * pow(1. - build, 3.) * 70.;

      vec3 v = rot * (q - focus); m = rot * m;
      float persp = 1. / (1. - v.z * .009);
      gl_Position = vec4(v.xy * persp * scale + shift, 0., 1.);

      float rim = pow(1. - abs(m.z), 1.6), front = smoothstep(-.35, .35, m.z);
      float along = p.y / 400.; if (shin) along = -along + 4.;
      float wave = fract(abs(along) / 62. - time * .11);
      float hot = smoothstep(.12, 0., abs(wave - .5)) * (.35 + .65 * h);
      float lit = (.2 + .8 * rim) * (.25 + .75 * front) * (.55 + .7 * h);
      vec3 c = mix(vec3(.62, .27, .14), vec3(1., .56, .26), min(lit * 1.5, 1.));
      c = mix(c, vec3(1., .9, .74), clamp(hot * .75 + pow(h, 14.) * .8, 0., 1.));
      if (part == 5.) c = vec3(.55, .85, 1.);
      float a = clamp(lit * (.95 + hot * 1.5), 0., 1.);
      if (part == 5.) a = .1 + .16 * h;
      if (dust > 0.) a = .28 * h * step(copy, .5);
      // the pelvis and ankle fade out instead of ending abruptly
      if (part == 4.) a *= .85;
      a *= smoothstep(-39., -27., p.y / 400.);
      a *= smoothstep(0., .35, build);
      a *= heat;
      col = vec4(c * a, a);
      gl_PointSize = size * persp * (.55 + .75 * h + hot * .5 + dust * h * 2.);
    }`;
  const FS = `
    precision mediump float; varying vec4 col;
    void main(){ float r = length(gl_PointCoord - .5); float k = smoothstep(.5, .12, r); gl_FragColor = col * k; }`;

  // focus: point (cm) to centre on; span: cm of leg visible top to bottom; angles in degrees
  const VIEWS = {
    leg:   { f: [0, 19, 0],    span: 69, yaw: -58, pitch: -48, roll: 0,   flex: 78, hip: 42, sway: 10 },
    hip:   { f: [0, 44.5, 0],  span: 29, yaw: -14, pitch: -8,  roll: 0,   flex: 15, hip: 8,  sway: 3 },
    femur: { f: [2, 22, 0],    span: 56, yaw: -38, pitch: -14, roll: -16, flex: 30, hip: 12, sway: 4 },
    knee:  { f: [0, .5, .6],   span: 27, yaw: -52, pitch: -26, roll: 0,   flex: 60, hip: 20, sway: 12 },
  };
  const KEYS = ["span", "yaw", "pitch", "roll", "flex", "hip", "sway"];

  const steps = [...document.querySelectorAll("[data-step]")];
  const slider = document.querySelector("#bend"), readout = document.querySelector("#bend-value");
  const toggle = document.querySelector("#motion");
  let paused = still.matches, visible = true, bend = null, clock = 0, last = 0, build = paused ? 1 : 0;
  let cur = null, queued = false, U, count, mouse = [0, 0], eased = [0, 0];

  const lerp = (a, b, t) => a + (b - a) * t;
  function target() {
    if (!steps.length) return { ...VIEWS[canvas.dataset.view] };
    const mid = innerHeight / 2;
    // position between step centres, held flat around each centre so the text can be read
    const c = steps.map(s => { const r = s.getBoundingClientRect(); return r.top + r.height / 2; });
    let i = c.findLastIndex(y => y <= mid + 1); if (i < 0) i = 0;
    const j = Math.min(i + 1, c.length - 1);
    let t = j === i ? 0 : Math.min(Math.max((mid - c[i]) / (c[j] - c[i]), 0), 1);
    t = Math.min(Math.max((t - .2) / .6, 0), 1); t = t * t * (3 - 2 * t);
    const A = VIEWS[steps[i].dataset.step], B = VIEWS[steps[j].dataset.step], o = { f: A.f.map((v, k) => lerp(v, B.f[k], t)) };
    for (const k of KEYS) o[k] = lerp(A[k], B[k], t);
    if (bend !== null && B === VIEWS.knee) { o.flex = lerp(o.flex, bend, t); o.sway *= 1 - t; }
    if (bend !== null && A === VIEWS.knee) { o.flex = bend; o.sway = 0; }
    return o;
  }

  function matrix(yaw, pitch, roll) { // row-major roll * yaw * pitch
    const r = Math.PI / 180, [cy, sy, cp, sp, cr, sr] = [Math.cos(yaw * r), Math.sin(yaw * r), Math.cos(pitch * r), Math.sin(pitch * r), Math.cos(roll * r), Math.sin(roll * r)];
    const m = [[cy, sy * sp, sy * cp], [0, cp, -sp], [-sy, cy * sp, cy * cp]];
    return [m[0].map((v, i) => cr * v - sr * m[1][i]), m[0].map((v, i) => sr * v + cr * m[1][i]), m[2]];
  }

  function frame(now) {
    queued = false;
    if (!visible) { last = 0; return; }
    const dt = last ? Math.min((now - last) / 1000, .05) : 0; last = now;
    if (!paused) { clock += dt; build = Math.min(build + dt / 2.2, 1); }
    const want = target(), k = paused || !cur ? 1 : 1 - Math.exp(-dt * 7);
    if (!cur) cur = want;
    for (const key of KEYS) cur[key] = lerp(cur[key], want[key], k);
    cur.f = cur.f.map((v, i) => lerp(v, want.f[i], k));
    eased = eased.map((v, i) => lerp(v, paused ? 0 : mouse[i], k * .5));

    const flex = cur.flex + Math.sin(clock * .8) * cur.sway;
    if (readout) { readout.textContent = Math.round(flex) + "°"; if (bend === null) slider.value = flex; }

    const dpr = Math.min(devicePixelRatio, 1.75), w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h);
    const wide = w / h > 1, span = cur.span * (wide ? 1 : 2.35), rad = Math.PI / 180;
    const m = matrix(cur.yaw + eased[0] * 7, cur.pitch + eased[1] * 5, cur.roll);
    gl.uniformMatrix3fv(U.rot, false, [m[0][0], m[1][0], m[2][0], m[0][1], m[1][1], m[2][1], m[0][2], m[1][2], m[2][2]]);
    gl.uniform3fv(U.focus, cur.f);
    gl.uniform2f(U.scale, 2 / span * h / w, 2 / span);
    gl.uniform2f(U.shift, wide ? .4 : 0, wide ? 0 : .5);
    gl.uniform1f(U.flex, flex * rad); gl.uniform1f(U.hip, cur.hip * rad);
    gl.uniform1f(U.time, clock); gl.uniform1f(U.build, build);
    const size = Math.max(h / 300 * Math.pow(60 / span, .6), 1.7), n = wide ? count : Math.min(count, 15000);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const pass = (copy, scale, heat, points) => { gl.uniform1f(U.copy, copy); gl.uniform1f(U.size, size * scale); gl.uniform1f(U.heat, heat); gl.drawArrays(gl.POINTS, 0, points); };
    pass(0, 9, .035, n / 2 | 0); // soft glow
    pass(0, 1, 1, n); pass(1, .85, .8, n);
    if (wide) pass(2, .7, .7, n);
    if (!paused) draw();
  }
  const draw = () => { if (!queued && U) { queued = true; requestAnimationFrame(frame); } };

  function start(buf) {
    const prog = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(prog, s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
    }
    gl.linkProgram(prog); gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, buf, gl.STATIC_DRAW);
    for (const [name, size, type, norm, off] of [["p", 3, gl.SHORT, false, 0], ["n", 3, gl.BYTE, true, 6], ["part", 1, gl.UNSIGNED_BYTE, false, 9]]) {
      const l = gl.getAttribLocation(prog, name); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, size, type, norm, 10, off);
    }
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    count = buf.byteLength / 10;
    U = Object.fromEntries(["rot", "focus", "scale", "shift", "flex", "hip", "time", "build", "size", "heat", "copy"].map(u => [u, gl.getUniformLocation(prog, u)]));
    draw();
  }

  function setPaused(v) {
    paused = v; last = 0; if (v) build = 1;
    if (toggle) toggle.textContent = v ? "Play animation" : "Pause animation";
    draw();
  }
  if (toggle) { toggle.hidden = false; toggle.onclick = () => setPaused(!paused); }
  still.addEventListener("change", e => setPaused(e.matches));
  setPaused(paused);
  if (slider) { slider.closest("[hidden]")?.removeAttribute("hidden"); slider.oninput = () => { bend = +slider.value; draw(); }; }
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; draw(); }).observe(canvas);
  addEventListener("scroll", draw, { passive: true });
  addEventListener("resize", draw);
  addEventListener("pointermove", e => { if (e.pointerType === "mouse") mouse = [e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1]; }, { passive: true });
  canvas.addEventListener("webglcontextlost", () => { U = null; fallback(); });

  fetch(canvas.dataset.src).then(r => { if (!r.ok) throw Error(r.status); return r.arrayBuffer(); }).then(start).catch(e => { console.error("Leg animation unavailable:", e); fallback(); });
})();
