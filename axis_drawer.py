from PIL import Image, ImageDraw, ImageFont
import numpy as np
import math

def draw_coordinate_axes(image, view_mode="frontal", scale=1.0):
    """
    Draws professional, high-visibility 3D coordinate axes in the bottom-left corner.
    view_mode: "frontal" (Z up, X right, Y diagonal) or "lateral" (Z up, Y right, X diagonal)
    """
    img = image.copy().convert("RGBA")
    w, h = img.size
    
    # Create overlay for smooth anti-aliased drawing and soft drop shadow
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Scale parameters according to image height (reference h = 1080)
    s = (h / 1080.0) * scale
    
    # Origin of axes in lower-left corner
    ox = int(75 * s)
    oy = int(h - 80 * s)
    
    axis_len = int(140 * s)
    diag_len = int(95 * s)
    diag_angle = math.radians(225) # 45 degrees down-left (towards viewer / depth)
    
    line_w = max(3, int(4.5 * s))
    arrow_size = int(14 * s)
    
    # Define endpoints
    # Vertical (Z)
    z_end = (ox, oy - axis_len)
    
    # Horizontal
    h_end = (ox + axis_len, oy)
    
    # Diagonal (depth)
    d_end = (ox + int(diag_len * math.cos(diag_angle)), oy - int(diag_len * math.sin(diag_angle)))
    
    # Arrow drawing helper
    def draw_arrow(p1, p2, color, width):
        draw.line([p1, p2], fill=color, width=width)
        # Arrowhead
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
        left = (p2[0] - arrow_size * ux + arrow_size * 0.45 * vx,
                p2[1] - arrow_size * uy + arrow_size * 0.45 * vy)
        right = (p2[0] - arrow_size * ux - arrow_size * 0.45 * vx,
                 p2[1] - arrow_size * uy - arrow_size * 0.45 * vy)
        draw.polygon([tip, left, right], fill=color)

    # Shadow helper (draw with soft dark stroke first for maximum pop)
    shadow_col = (20, 25, 35, 160)
    for off in [(-1,-1), (1,-1), (-1,1), (1,1), (0,2), (0,-1), (2,0), (-1,0)]:
        sox, soy = ox + off[0], oy + off[1]
        draw_arrow((sox, soy), (z_end[0] + off[0], z_end[1] + off[1]), shadow_col, line_w + 2)
        draw_arrow((sox, soy), (h_end[0] + off[0], h_end[1] + off[1]), shadow_col, line_w + 2)
        draw_arrow((sox, soy), (d_end[0] + off[0], d_end[1] + off[1]), shadow_col, line_w + 2)
        
    # Main axes in crisp bright white
    white_col = (255, 255, 255, 255)
    draw_arrow((ox, oy), z_end, white_col, line_w)
    draw_arrow((ox, oy), h_end, white_col, line_w)
    draw_arrow((ox, oy), d_end, white_col, line_w)
    
    # Draw Origin Dot
    r = int(4 * s)
    draw.ellipse([ox - r, oy - r, ox + r, oy + r], fill=white_col)
    
    # Fonts
    font_size = max(16, int(30 * s))
    try:
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except:
        try:
            font = ImageFont.truetype("calibrib.ttf", font_size)
        except:
            font = ImageFont.load_default()
            
    # Labels depending on view mode:
    if view_mode == "frontal":
        label_z = "Z"
        label_h = "X"
        label_d = "Y"
    else: # lateral
        label_z = "Z"
        label_h = "Y"
        label_d = "X"
        
    # Text positions
    z_pos = (z_end[0] - int(10 * s), z_end[1] - int(38 * s))
    h_pos = (h_end[0] + int(14 * s), h_end[1] - int(18 * s))
    d_pos = (d_end[0] - int(32 * s), d_end[1] + int(4 * s))
    
    # Text shadow & text
    for pos, label in [(z_pos, label_z), (h_pos, label_h), (d_pos, label_d)]:
        for off in [(-1,-1), (1,-1), (-1,1), (1,1), (0,2), (2,0)]:
            draw.text((pos[0] + off[0], pos[1] + off[1]), label, fill=(15, 20, 30, 200), font=font)
        draw.text(pos, label, fill=(255, 255, 255, 255), font=font)
        
    # Composite
    out = Image.alpha_composite(img, overlay)
    return out.convert("RGB")

print("draw_coordinate_axes function defined.")
