import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import splprep, splev
import math

W, H = 1920, 1080

# 1. Define Stone Parameters (Fixed across all 3 images)
STONE_POS = (1300, 720)
STONE_RADIUS = 36

# Generate a high-resolution realistic mineral stone texture
def generate_stone_sprite(radius):
    size = int(radius * 4.5)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx, cy = size // 2, size // 2
    
    # Generate irregular organic 3D rock shape
    np.random.seed(42)
    angles = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    # Multi-harmonic organic contour
    r_contour = radius * (1.0 + 
                          0.12 * np.sin(3 * angles) + 
                          0.09 * np.cos(5 * angles + 1.2) + 
                          0.05 * np.sin(9 * angles + 2.5) +
                          0.03 * np.cos(14 * angles))
    
    arr = np.zeros((size, size, 4), dtype=np.float32)
    
    # Lighting direction for 3D rock
    lx, ly, lz = -0.4, -0.6, 0.7
    llen = math.sqrt(lx*lx + ly*ly + lz*lz)
    lx, ly, lz = lx/llen, ly/llen, lz/llen
    
    y_grid, x_grid = np.ogrid[:size, :size]
    dx = x_grid - cx
    dy = y_grid - cy
    dist = np.sqrt(dx*dx + dy*dy)
    phi = np.arctan2(dy, dx) % (2 * np.pi)
    
    # Interpolate contour radius for each angle
    idx = (phi / (2 * np.pi) * 360).astype(int) % 360
    max_r = r_contour[idx]
    
    mask = dist <= max_r
    
    # Normalized depth for 3D hemisphere
    norm_dist = np.clip(dist / (max_r + 1e-5), 0, 1)
    nz = np.sqrt(1.0 - norm_dist**2)
    nx = dx / (max_r + 1e-5)
    ny = dy / (max_r + 1e-5)
    
    # Add noise / bumpy texture to normals
    noise1 = np.sin(dx * 0.3) * np.cos(dy * 0.3) * 0.15
    noise2 = np.sin(dx * 0.7 + dy * 0.5) * 0.1
    nx = np.clip(nx + noise1, -1, 1)
    ny = np.clip(ny + noise2, -1, 1)
    nlen = np.sqrt(nx*nx + ny*ny + nz*nz + 1e-5)
    nx, ny, nz = nx/nlen, ny/nlen, nz/nlen
    
    # Diffuse lighting
    dot = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    ambient = 0.25
    diffuse = dot * 0.75
    light = ambient + diffuse
    
    # Specular highlights (crystalline mineral glints)
    rx = 2 * dot * nx - lx
    ry = 2 * dot * ny - ly
    rz = 2 * dot * nz - lz
    spec = np.clip(rz, 0, 1) ** 18 * 0.4
    
    # Realistic mineral rock colors (calcium oxalate: cream, ivory, beige, subtle grey crevices)
    base_r, base_g, base_b = 215, 195, 165
    dark_r, dark_g, dark_b = 135, 115, 90
    
    # Crevice factor
    crevice = 1.0 - 0.25 * (np.sin(dx * 0.45) * np.sin(dy * 0.45))
    
    r_col = np.clip((dark_r + (base_r - dark_r) * light) * crevice + spec * 255, 0, 255)
    g_col = np.clip((dark_g + (base_g - dark_g) * light) * crevice + spec * 255, 0, 255)
    b_col = np.clip((dark_b + (base_b - dark_b) * light) * crevice + spec * 255, 0, 255)
    
    # Antialiased edge
    edge_alpha = np.clip((max_r - dist + 1.0) / 1.5, 0, 1)
    alpha = np.where(mask, edge_alpha * 255, 0)
    
    arr[..., 0] = r_col
    arr[..., 1] = g_col
    arr[..., 2] = b_col
    arr[..., 3] = alpha
    
    return Image.fromarray(arr.astype(np.uint8))

stone_img = generate_stone_sprite(STONE_RADIUS)
print("Stone sprite generated, size:", stone_img.size)
