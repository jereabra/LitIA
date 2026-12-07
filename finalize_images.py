import os
import shutil
from PIL import Image, ImageOps

artifact_dir = r"C:\Users\jerem\.gemini\antigravity\brain\d41042b7-e874-4abd-bae9-4abaf79d22b4"

img_frontal = Image.open("vista_frontal_render.png")
img_lateral = Image.open("vista_lateral_render.png")

# Let's check size
print("Original sizes:", img_frontal.size, img_lateral.size)

# Resize to clean 1920x1080 if needed, or keep high-res 1898x926 (approx 16:9)
target_w = 1920
target_h = int(1920 * img_frontal.height / img_frontal.width)
frontal_hd = img_frontal.resize((target_w, target_h), Image.Resampling.LANCZOS)
lateral_hd = img_lateral.resize((target_w, target_h), Image.Resampling.LANCZOS)

# Save individual images
frontal_path = os.path.join(artifact_dir, "vista_frontal_corregida.png")
lateral_path = os.path.join(artifact_dir, "vista_lateral_corregida.png")

frontal_hd.save(frontal_path, "PNG", quality=100)
lateral_hd.save(lateral_path, "PNG", quality=100)
print("Saved frontal to:", frontal_path)
print("Saved lateral to:", lateral_path)

# Also create a side-by-side comparative panel (both views together)
gap = 24
combo_w = target_w * 2 + gap
combo_h = target_h
combo = Image.new("RGB", (combo_w, combo_h), (218, 226, 235))
combo.paste(frontal_hd, (0, 0))
combo.paste(lateral_hd, (target_w + gap, 0))

combo_path = os.path.join(artifact_dir, "comparativa_urologica_completa.png")
combo.save(combo_path, "PNG", quality=95)
print("Saved combo to:", combo_path)
