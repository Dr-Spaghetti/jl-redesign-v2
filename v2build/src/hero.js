// WebGL hero: the live site's 313-city coverage map as a tilted 3D surface with light pins.
import { WebGLRenderer, Scene, PerspectiveCamera, Group, PlaneGeometry, MeshBasicMaterial, Mesh, CanvasTexture,
  SRGBColorSpace, BufferGeometry, Float32BufferAttribute, Points, ShaderMaterial, AdditiveBlending, InstancedMesh,
  CylinderGeometry, Object3D, Color, Raycaster, Vector2, Vector3, Plane, Fog, LinearMipmapLinearFilter } from 'three';

export async function initHero(opts) {
  const { canvas, readout, reduced, lite } = opts;
  const data = await (await fetch('/assets/data/us.json')).json();
  const W = data.w, H = data.h, S = 10 / W;           // map units: 10 wide
  const toXZ = (x, y) => [(x - W / 2) * S, (y - H / 2) * S];

  let renderer;
  try { renderer = new WebGLRenderer({ canvas, antialias: !lite, alpha: true, powerPreference: lite ? 'low-power' : 'high-performance' }); }
  catch (e) { return null; }
  const dpr = Math.min(window.devicePixelRatio || 1, lite ? 1.25 : 1.75);
  renderer.setPixelRatio(dpr);
  renderer.setClearColor(0x000000, 0);
  const scene = new Scene();
  scene.fog = new Fog(new Color('#071a24'), 15, 30);
  const camera = new PerspectiveCamera(34, 1, 0.1, 60);
  const root = new Group(); scene.add(root);

  // --- land texture (drawn from the SVG path) ---
  const TW = lite ? 1440 : 2048, TH = Math.round(TW * H / W);
  const c2 = document.createElement('canvas'); c2.width = TW; c2.height = TH;
  const g = c2.getContext('2d'); const k = TW / W;
  g.scale(k, k);
  const land = new Path2D(data.land);
  const grd = g.createLinearGradient(0, 0, W, H);
  grd.addColorStop(0, '#103b44'); grd.addColorStop(1, '#0b2a3a');
  g.fillStyle = grd; g.fill(land);
  const pc = document.createElement('canvas'); pc.width = pc.height = Math.round(7 * k);
  const pg = pc.getContext('2d'); pg.fillStyle = 'rgba(120, 240, 200, 0.16)'; pg.beginPath(); pg.arc(2 * k, 2 * k, 0.9 * k, 0, 6.283); pg.fill();
  const pat = g.createPattern(pc, 'repeat'); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.scale(k, k); g.fillStyle = pat;
  if (pat.setTransform) pat.setTransform(new DOMMatrix().scale(1 / k)); g.fill(land); g.restore();
  g.strokeStyle = 'rgba(24, 203, 150, 0.55)'; g.lineWidth = 1.1; g.stroke(land);
  const tex = new CanvasTexture(c2); tex.colorSpace = SRGBColorSpace; tex.anisotropy = 4; tex.minFilter = LinearMipmapLinearFilter;
  const plane = new Mesh(new PlaneGeometry(10, 10 * H / W), new MeshBasicMaterial({ map: tex, transparent: true }));
  plane.rotation.x = -Math.PI / 2; plane.renderOrder = 0; root.add(plane);

  // ground halo grid (points) under the map for depth
  const gp = []; const span = 16;
  for (let x = -span; x <= span; x += 0.5) for (let z = -span * 0.7; z <= span * 0.7; z += 0.5) gp.push(x, -0.02, z);
  const gGeo = new BufferGeometry(); gGeo.setAttribute('position', new Float32BufferAttribute(gp, 3));
  const gMat = new ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uSize: { value: 2.0 * dpr } },
    vertexShader: `uniform float uSize; varying float vD; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.); vD=length(position.xz); gl_PointSize=uSize; gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying float vD; void main(){ float a=smoothstep(14.,4.,vD)*0.22; gl_FragColor=vec4(0.42,0.85,0.75,a); }` });
  root.add(new Points(gGeo, gMat));

  // --- pins ---
  const N = data.cities.length; const pos = []; const seeds = [];
  data.cities.forEach(([x, y], i) => { const [px, pz] = toXZ(x, y); pos.push(px, 0, pz); seeds.push(Math.random()); });
  const beamGeo = new CylinderGeometry(0.02, 0.02, 1, 6, 1, true); beamGeo.translate(0, 0.5, 0);
  const beamMat = new MeshBasicMaterial({ color: new Color('#18cb96'), transparent: true, opacity: 0.8, blending: AdditiveBlending, depthWrite: false });
  const beams = new InstancedMesh(beamGeo, beamMat, N); beams.renderOrder = 2; beams.frustumCulled = false; root.add(beams);
  const headGeo = new BufferGeometry(); headGeo.setAttribute('position', new Float32BufferAttribute(new Float32Array(pos), 3));
  const lift = new Float32Array(N); headGeo.setAttribute('aLift', new Float32BufferAttribute(lift, 1));
  const hot = new Float32Array(N); headGeo.setAttribute('aHot', new Float32BufferAttribute(hot, 1));
  const headMat = new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending,
    uniforms: { uSize: { value: (lite ? 170 : 190) * dpr }, uTime: { value: 0 } },
    vertexShader: `attribute float aLift; attribute float aHot; uniform float uSize; varying float vHot;
      void main(){ vec3 p=position; p.y+=aLift; vHot=aHot; vec4 mv=modelViewMatrix*vec4(p,1.); gl_PointSize=uSize*(0.55+aHot*0.9)/-mv.z; gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying float vHot; void main(){ vec2 c=gl_PointCoord-0.5; float d=length(c); float core=smoothstep(0.12,0.0,d); float glow=pow(smoothstep(0.5,0.0,d),2.2)*0.9;
      vec3 col=mix(vec3(0.09,0.8,0.59), vec3(0.85,1.0,0.94), core*0.8+vHot*0.3); gl_FragColor=vec4(col,(core+glow)*(0.85+vHot*0.6)); }` });
  const heads = new Points(headGeo, headMat); heads.renderOrder = 3; heads.frustumCulled = false; root.add(heads);

  // --- interaction ---
  const ray = new Raycaster(); const m2 = new Vector2(0, 0); const target = new Vector2(0, 0); const ground = new Plane(new Vector3(0, 1, 0), 0);
  const hit = new Vector3(999, 0, 999); let pointerIn = false;
  const onMove = (e) => { const r = canvas.getBoundingClientRect(); target.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); pointerIn = true; window.__heroPointer = !coarse; };
  const host = canvas.parentElement;
  host.addEventListener('pointermove', onMove, { passive: true });
  host.addEventListener('pointerleave', () => { pointerIn = false; window.__heroPointer = false; target.set(0, 0); });
  const coarse = matchMedia('(pointer: coarse)').matches;
  const featuredNames = ['Atlanta, GA','Los Angeles, CA','Miami, FL','New York, NY','Chicago, IL','Dallas, TX','Houston, TX'];
  const featured = featuredNames.map(n => data.cities.findIndex(c => c[2] === n)).filter(i => i >= 0);
  let cycleI = 0, lastCycle = 0;

  const dummy = new Object3D(); const heights = new Float32Array(N);
  let w = 0, h = 0;
  function resize() { const r = host.getBoundingClientRect(); w = r.width; h = r.height; renderer.setSize(w, h, false); camera.aspect = w / h; const nar = w < 760; camera.fov = nar ? 58 : 34; if (nar) camera.setViewOffset(w, h, 0, h * 0.04, w, h); else camera.clearViewOffset(); camera.updateProjectionMatrix(); }
  resize(); window.addEventListener('resize', resize);

  let t0 = performance.now(), running = true, visible = true, lastNear = -1;
  if (featured.length && readout) { readout.textContent = data.cities[featured[0]][2]; lastNear = featured[0]; }
  const io = new IntersectionObserver(([en]) => { visible = en.isIntersecting; }, { threshold: 0 }); io.observe(host);
  document.addEventListener('visibilitychange', () => { running = !document.hidden; });

  function frame(now) {
    const t = (now - t0) / 1000;
    const prog = window.__heroProgress || 0;               // 0..1 as the hero scrolls away
    m2.lerp(target, reduced ? 1 : 0.06);
    const narrow = w < 760;
    // camera: high oblique view, dollies in and tilts with scroll
    const baseY = narrow ? 9.6 : 7.4, baseZ = narrow ? 7.4 : 7.2;
    camera.position.set(m2.x * 0.9 + (narrow ? 0 : -1.2), baseY - prog * 2.6 + m2.y * 0.4, baseZ - prog * 2.2);
    camera.lookAt(narrow ? 0 : -0.6 + m2.x * 0.3, 0, (narrow ? 0.6 : 0.2) + prog * 0.8);
    root.rotation.y = -0.12 + m2.x * 0.06 + prog * 0.25;
    // pointer on the map surface
    if (pointerIn) { ray.setFromCamera(m2, camera); ray.ray.intersectPlane(ground, hit); root.worldToLocal(hit); } else hit.set(999, 0, 999);
    // coverage sweep west to east every 7s
    const sweepX = ((t % 7) / 7) * 14 - 7;
    let near = -1, nd = 0.5;
    for (let i = 0; i < N; i++) {
      const x = pos[i * 3], z = pos[i * 3 + 2];
      const dm = Math.hypot(x - hit.x, z - hit.z);
      const mouse = Math.max(0, 1 - dm / 1.1);
      const sweep = reduced ? 0 : Math.max(0, 1 - Math.abs(x - sweepX) / 0.6);
      const hTarget = 0.22 + seeds[i] * 0.3 + mouse * 1.3 + sweep * 0.45;
      heights[i] += (hTarget - heights[i]) * (reduced ? 1 : 0.12);
      dummy.position.set(x, 0, z); dummy.scale.set(1 + mouse * 1.5, heights[i], 1 + mouse * 1.5); dummy.updateMatrix(); beams.setMatrixAt(i, dummy.matrix);
      lift[i] = heights[i]; hot[i] = Math.min(1, mouse * 1.2 + sweep * 0.6);
      if (dm < nd) { nd = dm; near = i; }
    }
    beams.instanceMatrix.needsUpdate = true; headGeo.attributes.aLift.needsUpdate = true; headGeo.attributes.aHot.needsUpdate = true;
    if ((!pointerIn || coarse) && featured.length) {
      if (now - lastCycle > 2500) { lastCycle = now; cycleI = (cycleI + 1) % featured.length; }
      near = featured[cycleI];
    }
    if (readout && near !== lastNear) { lastNear = near; readout.textContent = near >= 0 ? data.cities[near][2] : readout.dataset.idle; }
    renderer.render(scene, camera);
  }
  function loop(now) { if (running && visible) frame(now); requestAnimationFrame(loop); }
  if (reduced) { frame(performance.now()); window.addEventListener('resize', () => frame(performance.now())); }
  else requestAnimationFrame(loop);
  canvas.classList.add("ready"); window.__heroDbg = { heights, pos, camera, beams };
  return { frame };
}
window.__initHero = initHero;
