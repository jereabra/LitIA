import os
import shutil
from PIL import Image

artifact_dir = r"C:\Users\jerem\.gemini\antigravity\brain\d41042b7-e874-4abd-bae9-4abaf79d22b4"

files = [
    "metafora_1_manguera_degrade.png",
    "metafora_2_pasa_por_piedra.png",
    "metafora_3_no_atraviesa.png"
]

# Copy individual images to artifact dir
for fname in files:
    src = fname
    dst = os.path.join(artifact_dir, fname)
    shutil.copy(src, dst)
    print(f"Copied {fname} -> {dst}")

# Create horizontal 3-panel composite (triptych)
im1 = Image.open("metafora_1_manguera_degrade.png")
im2 = Image.open("metafora_2_pasa_por_piedra.png")
im3 = Image.open("metafora_3_no_atraviesa.png")

# Scale each panel to 1280x720 for a crisp 3840x720 (4K wide) composite
panel_w, panel_h = 1280, 720
p1 = im1.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
p2 = im2.resize((panel_w, panel_h), Image.Resampling.LANCZOS)
p3 = im3.resize((panel_w, panel_h), Image.Resampling.LANCZOS)

border_w = 4
total_w = panel_w * 3 + border_w * 2
total_h = panel_h

triptych = Image.new("RGB", (total_w, total_h), (25, 30, 40))
triptych.paste(p1, (0, 0))
triptych.paste(p2, (panel_w + border_w, 0))
triptych.paste(p3, (panel_w * 2 + border_w * 2, 0))

triptych_path = os.path.join(artifact_dir, "metafora_trilogia_comparativa.png")
triptych.save(triptych_path, "PNG", quality=95)
triptych.save("metafora_trilogia_comparativa.png", "PNG", quality=95)

print("Saved triptych to:", triptych_path)
