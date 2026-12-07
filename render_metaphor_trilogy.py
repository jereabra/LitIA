import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import splprep, splev
import math
import os

W, H = 1920, 1080
STONE_POS = (1300, 720)
STONE_RADIUS = 38

# Control points
pts_through = np.array([
    [360, -40],
    [410, 150],
    [580, 290],
    [800, 410],
    [1010, 510],
    [1180, 610],
    [1300, 720],   # Stone position
    [1380, 830],
    [1440, 950],
    [1480, 1120]
])

pts_bypass = np.array([
    [360, -40],
    [410, 150],
    [580, 290],
    [800, 410],
    [980, 510],
    [1090, 620],
    [1155, 730],   # Bypasses ~145px to the left of the stone
    [1210, 850],
    [1300, 970],
    [1370, 1120]
])

def evaluate_spline(pts, n_samples=3000):
    tck, u = splprep([pts[:, 0], pts[:, 1]], s=0, k=3)
    u_fine = np.linspace(0, 1, n_samples)
    x_fine, y_fine = splev(u_fine, tck)
    return np.column_stack([x_fine, y_fine]), u_fine

def generate_stone_sprite(radius):
    size = int(radius * 4.5)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx, cy = size // 2, size // 2
    
    np.random.seed(42)
    angles = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    r_contour = radius * (1.0 + 
                          0.14 * np.sin(3 * angles) + 
                          0.08 * np.cos(5 * angles + 1.2) + 
                          0.05 * np.sin(8 * angles + 2.5) +
                          0.03 * np.cos(15 * angles))
    
    arr = np.zeros((size, size, 4), dtype=np.float32)
    
    lx, ly, lz = -0.45, -0.65, 0.65
    llen = math.sqrt(lx*lx + ly*ly + lz*lz)
    lx, ly, lz = lx/llen, ly/llen, lz/llen
    
    y_grid, x_grid = np.ogrid[:size, :size]
    dx = x_grid - cx
    dy = y_grid - cy
    dist = np.sqrt(dx*dx + dy*dy)
    phi = np.arctan2(dy, dx) % (2 * np.pi)
    
    idx = (phi / (2 * np.pi) * 360).astype(int) % 360
    max_r = r_contour[idx]
    
    mask = dist <= max_r
    
    norm_dist = np.clip(dist / (max_r + 1e-5), 0, 1)
    nz = np.sqrt(1.0 - norm_dist**2)
    nx = dx / (max_r + 1e-5)
    ny = dy / (max_r + 1e-5)
    
    noise1 = np.sin(dx * 0.28) * np.cos(dy * 0.28) * 0.16
    noise2 = np.sin(dx * 0.65 + dy * 0.45) * 0.11
    nx = np.clip(nx + noise1, -1, 1)
    ny = np.clip(ny + noise2, -1, 1)
    nlen = np.sqrt(nx*nx + ny*ny + nz*nz + 1e-5)
    nx, ny, nz = nx/nlen, ny/nlen, nz/nlen
    
    dot = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    ambient = 0.35
    diffuse = dot * 0.65
    light = ambient + diffuse
    
    rz = 2 * dot * nz - lz
    spec = np.clip(rz, 0, 1) ** 14 * 0.45
    
    # Mineral calcium rock colors
    base_r, base_g, base_b = 230, 215, 185
    dark_r, dark_g, dark_b = 145, 125, 95
    crevice = 1.0 - 0.25 * (np.sin(dx * 0.4) * np.sin(dy * 0.4))
    
    r_col = np.clip((dark_r + (base_r - dark_r) * light) * crevice + spec * 255, 0, 255)
    g_col = np.clip((dark_g + (base_g - dark_g) * light) * crevice + spec * 255, 0, 255)
    b_col = np.clip((dark_b + (base_b - dark_b) * light) * crevice + spec * 255, 0, 255)
    
    edge_alpha = np.clip((max_r - dist + 1.2) / 1.5, 0, 1)
    alpha = np.where(mask, edge_alpha * 255, 0)
    
    arr[..., 0] = r_col
    arr[..., 1] = g_col
    arr[..., 2] = b_col
    arr[..., 3] = alpha
    
    return Image.fromarray(arr.astype(np.uint8))

stone_sprite = generate_stone_sprite(STONE_RADIUS)

def render_scene(mode="fade"):
    """
    mode: "fade" (Image 1: fades to black before stone)
          "through" (Image 2: stays visible, passes through stone)
          "bypass" (Image 3: stays visible, bypasses stone)
    """
    # Background: deep velvety dark space with ultra-subtle vignette
    base = Image.new("RGB", (W, H), (4, 6, 9))
    
    # Spline selection
    if mode == "bypass":
        curve, u_vals = evaluate_spline(pts_bypass)
    else:
        curve, u_vals = evaluate_spline(pts_through)
        
    # Precompute tangents and normals
    tangents = np.zeros_like(curve)
    tangents[:-1] = curve[1:] - curve[:-1]
    tangents[-1] = tangents[-2]
    t_norms = np.linalg.norm(tangents, axis=1, keepdims=True) + 1e-6
    tangents = tangents / t_norms
    
    normals = np.column_stack([-tangents[:, 1], tangents[:, 0]])
    
    # Compute opacity along the tube
    if mode == "fade":
        # Full opacity until u = 0.28, then smooth cosine fade to 0 at u = 0.58
        opacities = np.ones(len(u_vals), dtype=np.float32)
        fade_start = 0.28
        fade_end = 0.58
        for i, u in enumerate(u_vals):
            if u < fade_start:
                opacities[i] = 1.0
            elif u > fade_end:
                opacities[i] = 0.0
            else:
                ratio = (u - fade_start) / (fade_end - fade_start)
                opacities[i] = 0.5 * (1.0 + math.cos(math.pi * ratio))
    else:
        opacities = np.ones(len(u_vals), dtype=np.float32)
        
    # Tube geometry layers
    tube_radius = 22.0
    
    # 1. Glow Layer (Bloom around tube)
    glow_canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_canvas)
    
    # Draw thicker translucent glow lines
    step = 3
    for i in range(0, len(curve) - step, step):
        op = float(opacities[i])
        if op <= 0.001:
            continue
        p1 = (curve[i, 0], curve[i, 1])
        p2 = (curve[i+step, 0], curve[i+step, 1])
        # Warm golden/amber glow
        glow_alpha = int(op * 95)
        glow_draw.line([p1, p2], fill=(255, 120, 20, glow_alpha), width=int(tube_radius * 2.8))
        
    glow_canvas = glow_canvas.filter(ImageFilter.GaussianBlur(radius=24))
    
    # 2. Main 3D Tube Layer
    tube_canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tube_draw = ImageDraw.Draw(tube_canvas)
    
    # We render cross-sections using overlapping strips
    # Tube profile: from u = -1 (left edge) to +1 (right edge)
    # 3D shading:
    # Core color: warm amber #ff881a
    # Specular highlight stripe at u = -0.35
    # Dark rim at edges u = +/- 1
    n_strips = 17
    strip_offsets = np.linspace(-1.0, 1.0, n_strips)
    
    for i in range(0, len(curve) - 2, 2):
        op = float(opacities[i])
        if op <= 0.001:
            continue
            
        pos = curve[i]
        norm = normals[i]
        
        pos_next = curve[i+2]
        norm_next = normals[i+2]
        
        for so in strip_offsets:
            p_curr = pos + norm * (so * tube_radius)
            p_next = pos_next + norm_next * (so * tube_radius)
            
            # Cross section shading:
            # Distance from center
            dist_c = abs(so)
            # Specular stripe around so = -0.35
            spec = math.exp(-((so + 0.35) / 0.22)**2)
            
            # Base amber color
            r_base = 255
            g_base = int(130 + 60 * (1.0 - dist_c))
            b_base = int(20 + 35 * (1.0 - dist_c))
            
            # Specular blend (bright white/yellow specular highlight)
            r = min(255, int(r_base + spec * 140))
            g = min(255, int(g_base + spec * 160))
            b = min(255, int(b_base + spec * 210))
            
            # Edge alpha falloff for cylindrical antialiasing
            edge_factor = math.sqrt(max(0.0, 1.0 - so**2))
            alpha = int(op * (180 * edge_factor + 75 * spec))
            alpha = min(255, max(0, alpha))
            
            w_strip = max(2, int(tube_radius * 2.2 / n_strips + 1.5))
            tube_draw.line([(p_curr[0], p_curr[1]), (p_next[0], p_next[1])],
                           fill=(r, g, b, alpha), width=w_strip)
                           
    # Smooth the tube slightly for ultra-clean anti-aliasing
    tube_canvas = tube_canvas.filter(ImageFilter.GaussianBlur(radius=0.7))
    
    # 3. Composite Scene
    # Base background
    final_img = base.copy().convert("RGBA")
    
    # Add ambient glow
    final_img = Image.alpha_composite(final_img, glow_canvas)
    
    # Add Stone:
    # Placement
    stone_x = int(STONE_POS[0] - stone_sprite.width // 2)
    stone_y = int(STONE_POS[1] - stone_sprite.height // 2)
    
    # Stone subtle ambient glow
    stone_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sg_draw = ImageDraw.Draw(stone_glow)
    sg_draw.ellipse([STONE_POS[0]-70, STONE_POS[1]-70, STONE_POS[0]+70, STONE_POS[1]+70],
                    fill=(240, 225, 190, 35))
    stone_glow = stone_glow.filter(ImageFilter.GaussianBlur(radius=20))
    final_img = Image.alpha_composite(final_img, stone_glow)
    
    if mode == "through":
        # Stone is inside the tube!
        # First draw the tube back/core
        final_img = Image.alpha_composite(final_img, tube_canvas)
        # Paste stone
        final_img.paste(stone_sprite, (stone_x, stone_y), stone_sprite)
        
        # Now draw a subtle translucent front-glass highlight/wrap over the stone!
        wrap_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wrap_draw = ImageDraw.Draw(wrap_overlay)
        # Find stone index on curve
        idx_stone = np.argmin(np.linalg.norm(curve - np.array(STONE_POS), axis=1))
        # Draw a translucent front cylinder sheath over the stone
        sheath_range = 65
        i_start = max(0, idx_stone - sheath_range)
        i_end = min(len(curve), idx_stone + sheath_range)
        for i in range(i_start, i_end - 2, 2):
            p1 = (curve[i, 0], curve[i, 1])
            p2 = (curve[i+2, 0], curve[i+2, 1])
            # Specular front shine over stone
            wrap_draw.line([p1, p2], fill=(255, 180, 70, 75), width=int(tube_radius * 2.2))
            wrap_draw.line([p1, p2], fill=(255, 255, 230, 95), width=int(tube_radius * 0.7))
        wrap_overlay = wrap_overlay.filter(ImageFilter.GaussianBlur(radius=1.5))
        final_img = Image.alpha_composite(final_img, wrap_overlay)
        
    elif mode == "fade":
        # Tube fades out well before stone. Paste stone directly!
        final_img = Image.alpha_composite(final_img, tube_canvas)
        final_img.paste(stone_sprite, (stone_x, stone_y), stone_sprite)
        
    else: # bypass
        # Tube stays visible, bypasses stone to the left
        final_img = Image.alpha_composite(final_img, tube_canvas)
        final_img.paste(stone_sprite, (stone_x, stone_y), stone_sprite)
        
    return final_img.convert("RGB")

print("Rendering Image 1: Fading hose (Mystery / Diagnostic dilemma)...")
img1 = render_scene("fade")
img1.save("metafora_1_manguera_degrade.png", quality=100)

print("Rendering Image 2: Hose passes through stone (Lito ureteral)...")
img2 = render_scene("through")
img2.save("metafora_2_pasa_por_piedra.png", quality=100)

print("Rendering Image 3: Hose bypasses stone (Flebolito)...")
img3 = render_scene("bypass")
img3.save("metafora_3_no_atraviesa.png", quality=100)

print("All 3 metaphor images rendered successfully!")
