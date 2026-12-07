import os

# We will read three.min.js and embed it directly into the new HTML
with open('three.min.js', 'r', encoding='utf-8') as f:
    three_js_code = f.read()

html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    background: #c5d4e2;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }}
  #canvas-container {{
    width: 1920px;
    height: 1080px;
    position: relative;
  }}
  canvas {{
    width: 1920px;
    height: 1080px;
    display: block;
  }}
  .axis-overlay {{
    position: absolute;
    bottom: 55px;
    left: 65px;
    width: 200px;
    height: 200px;
    pointer-events: none;
    filter: drop-shadow(0 2px 5px rgba(0,0,0,0.15));
  }}
</style>
<script>{three_js_code}</script>
</head>
<body>
<div id="canvas-container">
  <canvas id="webgl-canvas"></canvas>
  <svg id="axis-svg" class="axis-overlay" viewBox="0 0 180 180"></svg>
</div>

<script>
const urlParams = new URLSearchParams(window.location.search);
const viewMode = urlParams.get('mode') || 'frontal';

const canvas = document.getElementById('webgl-canvas');
const renderer = new THREE.WebGLRenderer({{
  canvas: canvas,
  antialias: true,
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance'
}});
renderer.setSize(1920, 1080);
renderer.setPixelRatio(1.0);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();

// Studio Background Gradient - Professional medical lighting studio
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 1024;
bgCanvas.height = 1024;
const bgCtx = bgCanvas.getContext('2d');
const grad = bgCtx.createRadialGradient(512, 380, 80, 512, 512, 700);
grad.addColorStop(0, '#eaf2f9');
grad.addColorStop(0.4, '#d4e1ed');
grad.addColorStop(0.8, '#b6c8d8');
grad.addColorStop(1, '#9eb4c6');
bgCtx.fillStyle = grad;
bgCtx.fillRect(0, 0, 1024, 1024);

const bgTexture = new THREE.CanvasTexture(bgCanvas);
scene.background = bgTexture;

// Camera
const camera = new THREE.PerspectiveCamera(25, 1920 / 1080, 0.1, 100);

// Lighting Setup: Multi-light studio
const ambientLight = new THREE.AmbientLight(0xffffff, 0.7);
scene.add(ambientLight);

// Key Light (Main soft light from top-front-right)
const keyLight = new THREE.DirectionalLight(0xfffaed, 1.35);
keyLight.position.set(8, 14, 10);
keyLight.castShadow = true;
keyLight.shadow.mapSize.width = 2048;
keyLight.shadow.mapSize.height = 2048;
keyLight.shadow.bias = -0.0003;
keyLight.shadow.radius = 2.0;
scene.add(keyLight);

// Fill Light (Soft cool fill from left)
const fillLight = new THREE.DirectionalLight(0xd9ebff, 0.75);
fillLight.position.set(-9, 7, 6);
scene.add(fillLight);

// Back / Rim Light (Crisp rim on glass edges and stones)
const rimLight = new THREE.DirectionalLight(0xffffff, 1.4);
rimLight.position.set(0, 9, -12);
scene.add(rimLight);

// Subtle Ground bounce
const bounceLight = new THREE.DirectionalLight(0xb5cadb, 0.35);
bounceLight.position.set(0, -6, 0);
scene.add(bounceLight);

// Floor Shadow Receiver
const floorGeo = new THREE.PlaneGeometry(40, 40);
const floorMat = new THREE.ShadowMaterial({{ opacity: 0.22 }});
const floor = new THREE.Mesh(floorGeo, floorMat);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -2.85;
floor.receiveShadow = true;
scene.add(floor);

// Elegant studio grid
const gridHelper = new THREE.GridHelper(30, 30, 0x768f9f, 0x9fb3c2);
gridHelper.position.y = -2.84;
gridHelper.material.opacity = 0.55;
gridHelper.material.transparent = true;
scene.add(gridHelper);

// Procedural Realistic Stone Texture
function createStoneTexture() {{
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 1024;
  const ctx = c.getContext('2d');
  
  // Base mineral tone: warm sandstone / calcium oxalate
  ctx.fillStyle = '#bfa580';
  ctx.fillRect(0, 0, 1024, 1024);

  const colors = [
    '#e2d2b8', '#cfbc9e', '#a88c67', '#8c704b',
    '#6e5535', '#f0e6d2', '#b3956c', '#544127'
  ];
  for (let i = 0; i < 45000; i++) {{
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    const r = Math.random() * 4.0 + 0.8;
    ctx.fillStyle = colors[Math.floor(Math.random() * colors.length)];
    ctx.globalAlpha = Math.random() * 0.45 + 0.15;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }}
  ctx.globalAlpha = 1.0;
  return new THREE.CanvasTexture(c);
}}

function createStoneBump() {{
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 1024;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#808080';
  ctx.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 50000; i++) {{
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    const r = Math.random() * 3.5 + 0.6;
    const v = Math.floor(Math.random() * 255);
    ctx.fillStyle = `rgb(${{v}},${{v}},${{v}})`;
    ctx.globalAlpha = 0.35;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }}
  ctx.globalAlpha = 1.0;
  return new THREE.CanvasTexture(c);
}}

const stoneTexture = createStoneTexture();
const stoneBump = createStoneBump();

// Stone Geometry generator with realistic mineral facets and organic bumps
function createStoneGeometry(baseRadius, sx, sy, sz, seed, isFaceted) {{
  const geo = new THREE.IcosahedronGeometry(baseRadius, 5);
  const pos = geo.attributes.position;
  
  for (let i = 0; i < pos.count; i++) {{
    let x = pos.getX(i);
    let y = pos.getY(i);
    let z = pos.getZ(i);
    
    const len = Math.sqrt(x*x + y*y + z*z);
    let nx = x / len;
    let ny = y / len;
    let nz = z / len;
    
    let disp = 1.0;
    // Low frequency organic contour
    disp += 0.20 * Math.sin(3.0 * nx + seed) * Math.cos(2.8 * ny);
    disp += 0.14 * Math.cos(4.2 * nz + seed*1.3) * Math.sin(3.5 * nx);
    // Medium frequency mineral ridges
    disp += 0.08 * Math.sin(7.5 * ny + seed) * Math.cos(7.0 * nz);
    // High frequency surface roughness
    disp += 0.035 * Math.sin(16.0 * nx) * Math.cos(15.0 * ny);
    
    if (isFaceted) {{
      // Add subtle crystalline facets
      disp += 0.05 * Math.round(Math.sin(5.0 * nx + 4.0 * nz) * 2.0) / 2.0;
    }}
    
    pos.setXYZ(i, nx * baseRadius * disp * sx,
                  ny * baseRadius * disp * sy,
                  nz * baseRadius * disp * sz);
  }}
  geo.computeVertexNormals();
  return geo;
}}

// Translucent Medical Amber Tube Generator
// Creates a double-walled hollow cylinder with smooth polished rims
function createHollowTube(height, outerR, innerR) {{
  const group = new THREE.Group();
  
  const outerGeo = new THREE.CylinderGeometry(outerR, outerR, height, 72, 1, true);
  const innerGeo = new THREE.CylinderGeometry(innerR, innerR, height, 72, 1, true);
  innerGeo.scale(-1, 1, 1);
  
  const topRingGeo = new THREE.RingGeometry(innerR, outerR, 72);
  topRingGeo.rotateX(-Math.PI / 2);
  topRingGeo.translate(0, height / 2, 0);

  const botRingGeo = new THREE.RingGeometry(innerR, outerR, 72);
  botRingGeo.rotateX(Math.PI / 2);
  botRingGeo.translate(0, -height / 2, 0);

  // High-End Translucent Amber Acrylic / Medical Glass Material
  // Rich amber color with high transparency, polished specular gloss, and fresnel
  const tubeMat = new THREE.MeshPhysicalMaterial({{
    color: 0xf5801e,       // Vibrant, elegant warm amber
    emissive: 0x3d1702,    // Subtle inner warm glow
    roughness: 0.10,
    metalness: 0.04,
    transmission: 0.68,   // Perfect balance: transparent yet rich color presence!
    ior: 1.48,
    thickness: 0.6,
    transparent: true,
    opacity: 0.85,
    clearcoat: 0.8,
    clearcoatRoughness: 0.08,
    side: THREE.DoubleSide,
    depthWrite: false
  }});

  // Stronger highlight rim material for top and bottom edges
  const rimMat = new THREE.MeshPhysicalMaterial({{
    color: 0xffa040,
    roughness: 0.15,
    metalness: 0.05,
    transmission: 0.5,
    transparent: true,
    opacity: 0.92,
    clearcoat: 1.0,
    side: THREE.DoubleSide
  }});

  const m1 = new THREE.Mesh(outerGeo, tubeMat);
  const m2 = new THREE.Mesh(innerGeo, tubeMat);
  const m3 = new THREE.Mesh(topRingGeo, rimMat);
  const m4 = new THREE.Mesh(botRingGeo, rimMat);
  
  m1.castShadow = true;
  m2.castShadow = true;
  m3.castShadow = true;
  m4.castShadow = true;

  group.add(m1);
  group.add(m2);
  group.add(m3);
  group.add(m4);
  
  return group;
}}

// Realistic Stone Material
const stoneMat = new THREE.MeshStandardMaterial({{
  map: stoneTexture,
  bumpMap: stoneBump,
  bumpScale: 0.07,
  roughness: 0.80,
  metalness: 0.06
}});

// Dimensions
const tubeH = 5.2;
const tubeOuterR = 1.15;
const tubeInnerR = 0.98;
const sepX = 2.65;

const tubeLeft = createHollowTube(tubeH, tubeOuterR, tubeInnerR);
const tubeRight = createHollowTube(tubeH, tubeOuterR, tubeInnerR);

// Stone 1: Pelvic calcification / Flebolito (slightly irregular/ovoid mineral)
const stone1Geo = createStoneGeometry(0.60, 1.25, 0.95, 1.05, 3.14, true);
const stone1 = new THREE.Mesh(stone1Geo, stoneMat);
stone1.castShadow = true;
stone1.receiveShadow = true;

// Stone 2: True ureteral calculus (nodular mineral)
const stone2Geo = createStoneGeometry(0.58, 1.05, 1.08, 1.02, 7.82, false);
const stone2 = new THREE.Mesh(stone2Geo, stoneMat);
stone2.castShadow = true;
stone2.receiveShadow = true;

if (viewMode === 'frontal') {{
  // -------------------------------------------------------------
  // VISTA FRONTAL (Coronal Projection)
  // -------------------------------------------------------------
  camera.position.set(0, 0.45, 15.6);
  camera.lookAt(0, -0.1, 0);

  // Left tube at X = -sepX
  tubeLeft.position.set(-sepX, 0, 0);
  
  // Left stone is at X = -sepX (exact same horizontal position as tube),
  // but in depth Z = 2.0 (in FRONT of the tube, outside!).
  // Because it aligns in X and Y with the tube, in front view it appears INSIDE!
  stone1.position.set(-sepX, 0.1, 2.0);

  // Right tube at X = +sepX
  tubeRight.position.set(sepX, 0, 0);
  // Right stone is inside right tube: X = +sepX, Z = 0
  stone2.position.set(sepX, 0.1, 0);

  scene.add(tubeLeft);
  scene.add(tubeRight);
  scene.add(stone1);
  scene.add(stone2);

  // Clean, professional medical coordinate axes (Frontal: X horizontal, Z vertical, Y depth)
  document.getElementById('axis-svg').innerHTML = `
    <defs>
      <marker id="arrowZ" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
        <polygon points="0 0, 8 4, 0 8" fill="#2563eb"/>
      </marker>
      <marker id="arrowX" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
        <polygon points="0 0, 8 4, 0 8" fill="#dc2626"/>
      </marker>
      <marker id="arrowY" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
        <polygon points="0 0, 8 4, 0 8" fill="#059669"/>
      </marker>
    </defs>
    <!-- Origin at (40, 135) -->
    <!-- Z axis: Vertical UP -->
    <line x1="40" y1="135" x2="40" y2="40" stroke="#2563eb" stroke-width="3.2" stroke-linecap="round" marker-end="url(#arrowZ)"/>
    <text x="40" y="26" fill="#1d4ed8" font-size="18" font-weight="800" text-anchor="middle" font-family="-apple-system, sans-serif">Z</text>
    
    <!-- X axis: Horizontal RIGHT -->
    <line x1="40" y1="135" x2="135" y2="135" stroke="#dc2626" stroke-width="3.2" stroke-linecap="round" marker-end="url(#arrowX)"/>
    <text x="153" y="141" fill="#b91c1c" font-size="18" font-weight="800" text-anchor="middle" font-family="-apple-system, sans-serif">X</text>
    
    <!-- Y axis: Depth (Isometric / Anteroposterior) -->
    <line x1="40" y1="135" x2="88" y2="95" stroke="#059669" stroke-width="3.2" stroke-linecap="round" marker-end="url(#arrowY)"/>
    <text x="103" y="90" fill="#047857" font-size="18" font-weight="800" text-anchor="middle" font-family="-apple-system, sans-serif">Y</text>
  `;

}} else {{
  // -------------------------------------------------------------
  // VISTA LATERAL (Sagittal Projection)
  // -------------------------------------------------------------
  camera.position.set(0, 0.45, 15.6);
  camera.lookAt(0, -0.1, 0);

  // Left tube at -sepX
  tubeLeft.position.set(-sepX, 0, 0);
  // Left stone is outside the tube (shifted horizontally along Y, which is the horizontal axis in lateral view)
  // Tube radius is 1.15. Stone at -sepX - 2.05 is clearly outside!
  stone1.position.set(-sepX - 2.05, 0.1, 0);

  // Right tube at +sepX
  tubeRight.position.set(sepX, 0, 0);
  // Right stone is inside the tube
  stone2.position.set(sepX, 0.1, 0);

  scene.add(tubeLeft);
  scene.add(tubeRight);
  scene.add(stone1);
  scene.add(stone2);

  // Clean, professional medical coordinate axes (Lateral: Y horizontal, Z vertical, X depth)
  document.getElementById('axis-svg').innerHTML = `
    <defs>
      <marker id="arrowZ" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
        <polygon points="0 0, 8 4, 0 8" fill="#2563eb"/>
      </marker>
      <marker id="arrowY" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
        <polygon points="0 0, 8 4, 0 8" fill="#059669"/>
      </marker>
      <marker id="arrowX" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
        <polygon points="0 0, 8 4, 0 8" fill="#dc2626"/>
      </marker>
    </defs>
    <!-- Origin at (40, 135) -->
    <!-- Z axis: Vertical UP -->
    <line x1="40" y1="135" x2="40" y2="40" stroke="#2563eb" stroke-width="3.2" stroke-linecap="round" marker-end="url(#arrowZ)"/>
    <text x="40" y="26" fill="#1d4ed8" font-size="18" font-weight="800" text-anchor="middle" font-family="-apple-system, sans-serif">Z</text>
    
    <!-- Y axis: Horizontal RIGHT (Anteroposterior) -->
    <line x1="40" y1="135" x2="135" y2="135" stroke="#059669" stroke-width="3.2" stroke-linecap="round" marker-end="url(#arrowY)"/>
    <text x="153" y="141" fill="#047857" font-size="18" font-weight="800" text-anchor="middle" font-family="-apple-system, sans-serif">Y</text>
    
    <!-- X axis: Depth (Transverse / Medial-Lateral) -->
    <line x1="40" y1="135" x2="88" y2="95" stroke="#dc2626" stroke-width="3.2" stroke-linecap="round" marker-end="url(#arrowX)"/>
    <text x="103" y="90" fill="#b91c1c" font-size="18" font-weight="800" text-anchor="middle" font-family="-apple-system, sans-serif">X</text>
  `;
}}

renderer.render(scene, camera);
window.renderDone = true;
</script>
</body>
</html>
"""

with open('render_view_v2.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("Saved render_view_v2.html")
