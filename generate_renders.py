import os
import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Create the HTML renderer file
html_content = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    background: #0f141c;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }
  #canvas-container {
    width: 1920px;
    height: 1080px;
    position: relative;
  }
  canvas {
    width: 1920px;
    height: 1080px;
    display: block;
  }
  .axis-overlay {
    position: absolute;
    bottom: 50px;
    left: 60px;
    width: 180px;
    height: 180px;
    pointer-events: none;
  }
</style>
<script src="three.min.js"></script>
</head>
<body>
<div id="canvas-container">
  <canvas id="webgl-canvas"></canvas>
  <svg id="axis-svg" class="axis-overlay" viewBox="0 0 160 160"></svg>
</div>

<script>
// Parse mode from URL query (?mode=frontal or ?mode=lateral)
const urlParams = new URLSearchParams(window.location.search);
const viewMode = urlParams.get('mode') || 'frontal';

const canvas = document.getElementById('webgl-canvas');
const renderer = new THREE.WebGLRenderer({
  canvas: canvas,
  antialias: true,
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance'
});
renderer.setSize(1920, 1080);
renderer.setPixelRatio(1.0);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

const scene = new THREE.Scene();

// Studio Background Gradient
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 512;
bgCanvas.height = 512;
const bgCtx = bgCanvas.getContext('2d');
const grad = bgCtx.createRadialGradient(256, 220, 50, 256, 256, 360);
// Elegant modern clinical studio background: soft neutral grey-blue
grad.addColorStop(0, '#eaf0f6');
grad.addColorStop(0.5, '#d9e2ec');
grad.addColorStop(1, '#bccad6');
bgCtx.fillStyle = grad;
bgCtx.fillRect(0, 0, 512, 512);

const bgTexture = new THREE.CanvasTexture(bgCanvas);
scene.background = bgTexture;

// Camera
// In frontal view, looking along Y axis. In lateral view, looking along X axis.
const camera = new THREE.PerspectiveCamera(26, 1920 / 1080, 0.1, 100);

// Lighting
const ambientLight = new THREE.AmbientLight(0xffffff, 0.65);
scene.add(ambientLight);

// Key Light (warm soft light)
const keyLight = new THREE.DirectionalLight(0xfffaf0, 1.3);
keyLight.position.set(7, 12, 8);
keyLight.castShadow = true;
keyLight.shadow.mapSize.width = 2048;
keyLight.shadow.mapSize.height = 2048;
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 30;
keyLight.shadow.camera.left = -8;
keyLight.shadow.camera.right = 8;
keyLight.shadow.camera.top = 8;
keyLight.shadow.camera.bottom = -8;
keyLight.shadow.bias = -0.0005;
keyLight.shadow.radius = 2.5;
scene.add(keyLight);

// Fill Light (cool soft fill from opposite side)
const fillLight = new THREE.DirectionalLight(0xedf4fc, 0.7);
fillLight.position.set(-8, 6, 4);
scene.add(fillLight);

// Rim / Back Light (crisp highlight on glass curves)
const rimLight = new THREE.DirectionalLight(0xffffff, 1.2);
rimLight.position.set(0, 8, -10);
scene.add(rimLight);

// Bottom bounce light
const bounceLight = new THREE.DirectionalLight(0xdde6ed, 0.4);
bounceLight.position.set(0, -6, 0);
scene.add(bounceLight);

// Elegant studio floor with subtle circular fade
const floorGeo = new THREE.PlaneGeometry(35, 35);
const floorMat = new THREE.ShadowMaterial({ opacity: 0.18 });
const floor = new THREE.Mesh(floorGeo, floorMat);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -2.8;
floor.receiveShadow = true;
scene.add(floor);

// Floor grid
const gridHelper = new THREE.GridHelper(24, 24, 0x8ea2b4, 0xb8c7d4);
gridHelper.position.y = -2.79;
gridHelper.material.opacity = 0.45;
gridHelper.material.transparent = true;
scene.add(gridHelper);

// Procedural stone texture
function createStoneTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  
  ctx.fillStyle = '#c7ab82';
  ctx.fillRect(0, 0, 512, 512);

  // Layers of mottled organic speckles
  const colors = ['#dfcbab', '#b3946a', '#8e714b', '#e8dcbe', '#6d5437', '#9e815b'];
  for (let i = 0; i < 18000; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    const r = Math.random() * 3.5 + 0.5;
    ctx.fillStyle = colors[Math.floor(Math.random() * colors.length)];
    ctx.globalAlpha = Math.random() * 0.4 + 0.1;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1.0;
  return new THREE.CanvasTexture(c);
}

const stoneTexture = createStoneTexture();

// Procedural stone bump map
function createStoneBump() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#808080';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 22000; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    const r = Math.random() * 3 + 0.5;
    const v = Math.floor(Math.random() * 255);
    ctx.fillStyle = `rgb(${v},${v},${v})`;
    ctx.globalAlpha = 0.25;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1.0;
  return new THREE.CanvasTexture(c);
}
const stoneBump = createStoneBump();

// Stone Geometry generator (irregular organic mineral calculus)
function createStoneGeometry(baseRadius, elongationX, elongationY, elongationZ, seed) {
  const geo = new THREE.IcosahedronGeometry(baseRadius, 5);
  const pos = geo.attributes.position;
  
  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    let y = pos.getY(i);
    let z = pos.getZ(i);
    
    // Normalize
    const len = Math.sqrt(x*x + y*y + z*z);
    let nx = x / len;
    let ny = y / len;
    let nz = z / len;
    
    // Organic multi-harmonic displacement
    let disp = 1.0;
    disp += 0.18 * Math.sin(3.5 * nx + seed) * Math.cos(3.2 * ny);
    disp += 0.12 * Math.cos(4.8 * nz + seed*1.5) * Math.sin(4.0 * nx);
    disp += 0.08 * Math.sin(8.0 * ny) * Math.cos(7.5 * nz);
    disp += 0.04 * Math.sin(16.0 * nx + 12.0 * ny);
    
    // Scale axes
    pos.setXYZ(i, nx * baseRadius * disp * elongationX,
                  ny * baseRadius * disp * elongationY,
                  nz * baseRadius * disp * elongationZ);
  }
  geo.computeVertexNormals();
  return geo;
}

// Hollow Glass Tube Generator
function createHollowTube(height, outerR, innerR) {
  const group = new THREE.Group();
  
  // Outer cylinder
  const outerGeo = new THREE.CylinderGeometry(outerR, outerR, height, 64, 1, true);
  // Inner cylinder (inverted normals)
  const innerGeo = new THREE.CylinderGeometry(innerR, innerR, height, 64, 1, true);
  innerGeo.scale(-1, 1, 1);
  
  // Top and bottom ring caps
  const topRingGeo = new THREE.RingGeometry(innerR, outerR, 64);
  topRingGeo.rotateX(-Math.PI / 2);
  topRingGeo.translate(0, height / 2, 0);

  const botRingGeo = new THREE.RingGeometry(innerR, outerR, 64);
  botRingGeo.rotateX(Math.PI / 2);
  botRingGeo.translate(0, -height / 2, 0);

  // Material: Gorgeous translucent medical amber / golden acrylic glass
  // Enhanced with fresnel and transmission
  const glassMat = new THREE.MeshPhysicalMaterial({
    color: 0xff8e26, // Warm translucent amber
    emissive: 0x441b03,
    roughness: 0.12,
    metalness: 0.05,
    transmission: 0.88,
    ior: 1.48,
    thickness: 0.45,
    transparent: true,
    opacity: 0.86,
    clearcoat: 0.6,
    clearcoatRoughness: 0.1,
    side: THREE.DoubleSide,
    depthWrite: false
  });

  const m1 = new THREE.Mesh(outerGeo, glassMat);
  const m2 = new THREE.Mesh(innerGeo, glassMat);
  const m3 = new THREE.Mesh(topRingGeo, glassMat);
  const m4 = new THREE.Mesh(botRingGeo, glassMat);
  
  m1.castShadow = true;
  m2.castShadow = true;
  m3.castShadow = true;
  m4.castShadow = true;

  group.add(m1);
  group.add(m2);
  group.add(m3);
  group.add(m4);
  
  return group;
}

// Stone Material
const stoneMat = new THREE.MeshStandardMaterial({
  map: stoneTexture,
  bumpMap: stoneBump,
  bumpScale: 0.05,
  roughness: 0.82,
  metalness: 0.08
});

// Scene Setup depending on View Mode:
// Tube dimensions
const tubeH = 5.2;
const tubeOuterR = 1.15;
const tubeInnerR = 0.98;

// Left & Right System Separation in camera-horizontal space
const sepX = 2.7;

// Create Two Tubes
const tubeLeft = createHollowTube(tubeH, tubeOuterR, tubeInnerR);
const tubeRight = createHollowTube(tubeH, tubeOuterR, tubeInnerR);

// Left stone: Phlebolith / False stone (slightly elongated/faceted)
const stone1Geo = createStoneGeometry(0.58, 1.25, 0.95, 1.1, 2.7);
const stone1 = new THREE.Mesh(stone1Geo, stoneMat);
stone1.castShadow = true;
stone1.receiveShadow = true;

// Right stone: Endoluminal Calculus / True stone (round/nodular)
const stone2Geo = createStoneGeometry(0.55, 1.05, 1.02, 1.08, 5.1);
const stone2 = new THREE.Mesh(stone2Geo, stoneMat);
stone2.castShadow = true;
stone2.receiveShadow = true;

if (viewMode === 'frontal') {
  // -------------------------------------------------------------
  // VISTA FRONTAL (Coronal Projection)
  // -------------------------------------------------------------
  // Camera looks from front along +Y axis (or slightly elevated for depth perception)
  camera.position.set(0, 0.4, 15.5);
  camera.lookAt(0, -0.1, 0);

  // Left tube at X = -sepX, Y = 0
  tubeLeft.position.set(-sepX, 0, 0);
  
  // Left stone is at X = -sepX (exact same horizontal position as tube),
  // but shifted along depth Y = 1.9 (in FRONT of the tube, outside!).
  // Because it aligns in X and Z with the tube, in front view it appears INSIDE!
  stone1.position.set(-sepX, 0.1, 1.9);

  // Right tube at X = +sepX, Y = 0
  tubeRight.position.set(sepX, 0, 0);
  
  // Right stone is inside the right tube: X = +sepX, Y = 0
  stone2.position.set(sepX, 0.1, 0);

  scene.add(tubeLeft);
  scene.add(tubeRight);
  scene.add(stone1);
  scene.add(stone2);

  // Axes SVG Overlay for Frontal View:
  // Visible plane is X (horizontal) and Z (vertical).
  // Depth axis is Y (pointing diagonally towards the viewer).
  document.getElementById('axis-svg').innerHTML = `
    <defs>
      <marker id="arrowZ" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto">
        <polygon points="0 0, 7 3.5, 0 7" fill="#3b82f6"/>
      </marker>
      <marker id="arrowX" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto">
        <polygon points="0 0, 7 3.5, 0 7" fill="#ef4444"/>
      </marker>
      <marker id="arrowY" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto">
        <polygon points="0 0, 7 3.5, 0 7" fill="#10b981"/>
      </marker>
    </defs>
    <!-- Origin at (35, 125) -->
    <!-- Z axis: Vertical UP -->
    <line x1="35" y1="125" x2="35" y2="40" stroke="#3b82f6" stroke-width="2.5" marker-end="url(#arrowZ)"/>
    <text x="35" y="28" fill="#1e3a8a" font-size="16" font-weight="700" text-anchor="middle" font-family="system-ui, sans-serif">Z</text>
    
    <!-- X axis: Horizontal RIGHT -->
    <line x1="35" y1="125" x2="120" y2="125" stroke="#ef4444" stroke-width="2.5" marker-end="url(#arrowX)"/>
    <text x="135" y="130" fill="#991b1b" font-size="16" font-weight="700" text-anchor="middle" font-family="system-ui, sans-serif">X</text>
    
    <!-- Y axis: Depth (Isometric / Anteroposterior) -->
    <line x1="35" y1="125" x2="80" y2="90" stroke="#10b981" stroke-width="2.5" marker-end="url(#arrowY)"/>
    <text x="94" y="86" fill="#065f46" font-size="16" font-weight="700" text-anchor="middle" font-family="system-ui, sans-serif">Y</text>
  `;

} else {
  // -------------------------------------------------------------
  // VISTA LATERAL (Sagittal Projection)
  // -------------------------------------------------------------
  // Camera looks at both tubes viewed from the lateral side.
  // In the lateral view, the horizontal axis is Y (Anterior-Posterior)!
  // The vertical axis is Z.
  // The depth axis is X.
  camera.position.set(0, 0.4, 15.5);
  camera.lookAt(0, -0.1, 0);

  // For Left Scenario (Left side of image):
  // Viewed laterally: The tube is at horizontal center of left slot (-sepX).
  // The stone is shifted along the horizontal axis Y: it is OUTSIDE the tube!
  tubeLeft.position.set(-sepX, 0, 0);
  // Shift stone to the left along the horizontal axis of the view (which is Y, rotated into view)
  // Here horizontal is screen X, representing Y!
  // Tube radius is 1.15. Stone at -sepX - 1.9 is clearly 1.9 units away, totally outside!
  stone1.position.set(-sepX - 1.9, 0.1, 0);

  // For Right Scenario (Right side of image):
  // Viewed laterally: The tube is at +sepX.
  // The stone is INSIDE the tube (at +sepX).
  tubeRight.position.set(sepX, 0, 0);
  stone2.position.set(sepX, 0.1, 0);

  scene.add(tubeLeft);
  scene.add(tubeRight);
  scene.add(stone1);
  scene.add(stone2);

  // Axes SVG Overlay for Lateral View:
  // In Lateral View, horizontal is Y (Anterior-Posterior), vertical is Z.
  // Depth axis is X.
  document.getElementById('axis-svg').innerHTML = `
    <defs>
      <marker id="arrowZ" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto">
        <polygon points="0 0, 7 3.5, 0 7" fill="#3b82f6"/>
      </marker>
      <marker id="arrowY" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto">
        <polygon points="0 0, 7 3.5, 0 7" fill="#10b981"/>
      </marker>
      <marker id="arrowX" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto">
        <polygon points="0 0, 7 3.5, 0 7" fill="#ef4444"/>
      </marker>
    </defs>
    <!-- Origin at (35, 125) -->
    <!-- Z axis: Vertical UP -->
    <line x1="35" y1="125" x2="35" y2="40" stroke="#3b82f6" stroke-width="2.5" marker-end="url(#arrowZ)"/>
    <text x="35" y="28" fill="#1e3a8a" font-size="16" font-weight="700" text-anchor="middle" font-family="system-ui, sans-serif">Z</text>
    
    <!-- Y axis: Horizontal RIGHT (Anteroposterior / Sagittal) -->
    <line x1="35" y1="125" x2="120" y2="125" stroke="#10b981" stroke-width="2.5" marker-end="url(#arrowY)"/>
    <text x="135" y="130" fill="#065f46" font-size="16" font-weight="700" text-anchor="middle" font-family="system-ui, sans-serif">Y</text>
    
    <!-- X axis: Depth (Transverse / Medial-Lateral) -->
    <line x1="35" y1="125" x2="80" y2="90" stroke="#ef4444" stroke-width="2.5" marker-end="url(#arrowX)"/>
    <text x="94" y="86" fill="#991b1b" font-size="16" font-weight="700" text-anchor="middle" font-family="system-ui, sans-serif">X</text>
  `;
}

// Render
renderer.render(scene, camera);
window.renderDone = true;
</script>
</body>
</html>
"""

with open("render_view.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("Saved render_view.html successfully")
