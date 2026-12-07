import os
from PIL import Image, ImageDraw, ImageFont
import math

artifact_dir = r"C:\Users\jerem\.gemini\antigravity\brain\d41042b7-e874-4abd-bae9-4abaf79d22b4"

path_frontal_raw = os.path.join(artifact_dir, "uro_frontal_pure_1792500281152.jpg")
path_lateral_raw = os.path.join(artifact_dir, "uro_lateral_pure_1792500339145.jpg")

im_frontal = Image.open(path_frontal_raw).convert("RGB")
im_lateral = Image.open(path_lateral_raw).convert("RGB")

print("Raw frontal size:", im_frontal.size)
print("Raw lateral size:", im_lateral.size)

def add_prominent_axes(image, view_mode="frontal"):
    img = image.copy().convert("RGBA")
    w, h = img.size
    
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Scale based on height
    s = h / 768.0  # reference 768px height
    
    # Origin position
    ox = int(70 * s)
    oy = int(h - 60 * s)
    
    axis_len = int(120 * s)
    diag_len = int(80 * s)
    diag_angle = math.radians(220)  # down-left / towards viewer
    
    line_w = max(4, int(4.5 * s))
    arrow_size = int(14 * s)
    
    z_end = (ox, oy - axis_len)
    h_end = (ox + axis_len, oy)
    d_end = (ox + int(diag_len * math.cos(diag_angle)), oy - int(diag_len * math.sin(diag_angle)))
    
    def draw_arrow(p1, p2, color, width, arr_len):
        draw.line([p1, p2], fill=color, width=width)
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        length = math.hypot(dx, dy)
        if length == 0:
            return
        ux = dx / length
        uy = dy / length
        vx = -uy
        vy = ux
        tip = p2
        left = (p2[0] - arr_len * ux + arr_len * 0.45 * vx,
                p2[1] - arr_len * uy + arr_len * 0.45 * vy)
        right = (p2[0] - arr_len * ux - arr_len * 0.45 * vx,
                 p2[1] - arr_len * uy - arr_len * 0.45 * vy)
        draw.polygon([tip, left, right], fill=color)

    # 1. Dark halo / shadow for maximum contrast and readability
    shadow_col = (10, 15, 25, 210)
    for off in [(-2,0), (2,0), (0,-2), (0,2), (-1,-1), (1,-1), (-1,1), (1,1), (0,3), (0,-1)]:
        sox, soy = ox + off[0], oy + off[1]
        draw_arrow((sox, soy), (z_end[0] + off[0], z_end[1] + off[1]), shadow_col, line_w + 3, arrow_size + 2)
        draw_arrow((sox, soy), (h_end[0] + off[0], h_end[1] + off[1]), shadow_col, line_w + 3, arrow_size + 2)
        draw_arrow((sox, soy), (d_end[0] + off[0], d_end[1] + off[1]), shadow_col, line_w + 3, arrow_size + 2)
        
    # 2. Main crisp white arrows
    white_col = (255, 255, 255, 255)
    draw_arrow((ox, oy), z_end, white_col, line_w, arrow_size)
    draw_arrow((ox, oy), h_end, white_col, line_w, arrow_size)
    draw_arrow((ox, oy), d_end, white_col, line_w, arrow_size)
    
    # Origin circle
    r = int(4.5 * s)
    draw.ellipse([ox - r - 1, oy - r - 1, ox + r + 1, oy + r + 1], fill=shadow_col)
    draw.ellipse([ox - r, oy - r, ox + r, oy + r], fill=white_col)
    
    # Labels
    font_size = max(20, int(28 * s))
    try:
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except:
        font = ImageFont.load_default()
        
    if view_mode == "frontal":
        label_z = "Z"
        label_h = "X"
        label_d = "Y"
    else:  # lateral
        label_z = "Z"
        label_h = "Y"
        label_d = "X"
        
    z_pos = (z_end[0] - int(9 * s), z_end[1] - int(34 * s))
    h_pos = (h_end[0] + int(12 * s), h_end[1] - int(16 * s))
    d_pos = (d_end[0] - int(28 * s), d_end[1] + int(2 * s))
    
    for pos, label in [(z_pos, label_z), (h_pos, label_h), (d_pos, label_d)]:
        for off in [(-2,0), (2,0), (0,-2), (0,2), (-1,-1), (1,-1), (-1,1), (1,1), (0,3)]:
            draw.text((pos[0] + off[0], pos[1] + off[1]), label, fill=(10, 15, 25, 230), font=font)
        draw.text(pos, label, fill=(255, 255, 255, 255), font=font)
        
    out = Image.alpha_composite(img, overlay)
    return out.convert("RGB")

print("Applying axes to frontal view...")
final_frontal = add_prominent_axes(im_frontal, view_mode="frontal")

print("Applying axes to lateral view...")
final_lateral = add_prominent_axes(im_lateral, view_mode="lateral")

# Save outputs
path_out_frontal = os.path.join(artifact_dir, "vista_frontal_corregida.png")
path_out_lateral = os.path.join(artifact_dir, "vista_lateral_corregida.png")

final_frontal.save(path_out_frontal, "PNG", quality=100)
final_lateral.save(path_out_lateral, "PNG", quality=100)

# Save also in workspace root for easy user access
final_frontal.save("vista_frontal_corregida.png", "PNG", quality=100)
final_lateral.save("vista_lateral_corregida.png", "PNG", quality=100)

# Create a side-by-side composite panel
w, h = final_frontal.size
gap = 14
combo = Image.new("RGB", (w * 2 + gap, h), (180, 195, 210))
combo.paste(final_frontal, (0, 0))
combo.paste(final_lateral, (w + gap, 0))

path_out_combo = os.path.join(artifact_dir, "comparativa_urologica_completa.png")
combo.save(path_out_combo, "PNG", quality=95)
combo.save("comparativa_urologica_completa.png", "PNG", quality=95)

print("Generated and saved all final images successfully!")
