import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from PIL import Image

options = Options()
options.add_argument('--headless=new')
options.add_argument('--window-size=1920,1080')
options.add_argument('--use-gl=angle')
options.add_argument('--use-angle=swiftshader')
options.add_argument('--enable-unsafe-swiftshader')
options.add_argument('--hide-scrollbars')
options.add_argument('--force-device-scale-factor=1')

driver = webdriver.Chrome(options=options)
driver.set_window_size(1920, 1080)

file_path = os.path.abspath('render_view_v2.html').replace('\\', '/')

artifact_dir = r"C:\Users\jerem\.gemini\antigravity\brain\d41042b7-e874-4abd-bae9-4abaf79d22b4"

print("Capturing frontal view v2...")
driver.get(f'file:///{file_path}?mode=frontal')
time.sleep(2)
driver.save_screenshot('vista_frontal_v2.png')

print("Capturing lateral view v2...")
driver.get(f'file:///{file_path}?mode=lateral')
time.sleep(2)
driver.save_screenshot('vista_lateral_v2.png')

driver.quit()

# Process and save final high-res images to workspace and artifact directory
frontal = Image.open('vista_frontal_v2.png')
lateral = Image.open('vista_lateral_v2.png')

# Save directly to artifact dir
path_frontal = os.path.join(artifact_dir, 'vista_frontal_corregida.png')
path_lateral = os.path.join(artifact_dir, 'vista_lateral_corregida.png')
frontal.save(path_frontal, 'PNG', quality=100)
lateral.save(path_lateral, 'PNG', quality=100)

# Save also in workspace root for easy user access
frontal.save('vista_frontal_corregida.png', 'PNG', quality=100)
lateral.save('vista_lateral_corregida.png', 'PNG', quality=100)

# Create a combined side-by-side comparison image
w, h = frontal.size
gap = 12
combo = Image.new("RGB", (w * 2 + gap, h), (180, 195, 210))
combo.paste(frontal, (0, 0))
combo.paste(lateral, (w + gap, 0))

path_combo = os.path.join(artifact_dir, 'comparativa_urologica_completa.png')
combo.save(path_combo, 'PNG', quality=95)
combo.save('comparativa_urologica_completa.png', 'PNG', quality=95)

print("Saved all images successfully!")
print("Frontal:", path_frontal)
print("Lateral:", path_lateral)
print("Combo:", path_combo)
