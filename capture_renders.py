import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from PIL import Image
import numpy as np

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

file_path = os.path.abspath('render_view_inlined.html').replace('\\', '/')

# 1. Frontal View
print("Loading frontal view...")
driver.get(f'file:///{file_path}?mode=frontal')
time.sleep(2)
driver.save_screenshot('vista_frontal_render.png')
print("Saved vista_frontal_render.png")

# 2. Lateral View
print("Loading lateral view...")
driver.get(f'file:///{file_path}?mode=lateral')
time.sleep(2)
driver.save_screenshot('vista_lateral_render.png')
print("Saved vista_lateral_render.png")

driver.quit()

# Verify brightness and content
for name in ['vista_frontal_render.png', 'vista_lateral_render.png']:
    im = Image.open(name)
    arr = np.array(im)
    print(name, 'size:', im.size, 'mean brightness:', np.mean(arr), 'min:', np.min(arr), 'max:', np.max(arr))
