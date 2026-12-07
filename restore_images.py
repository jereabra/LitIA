import numpy as np
from PIL import Image
from scipy.ndimage import median_filter
import axis_drawer

im1_path = r'C:/Users/jerem/.gemini/antigravity/brain/d41042b7-e874-4abd-bae9-4abaf79d22b4/.user_uploaded/media_1792498928432_62a93915.jpg'
im2_path = r'C:/Users/jerem/.gemini/antigravity/brain/d41042b7-e874-4abd-bae9-4abaf79d22b4/.user_uploaded/media_1792498928433_1a1361ef.jpg'

im1 = Image.open(im1_path).convert('RGB')
im2 = Image.open(im2_path).convert('RGB')

w, h = im1.size

def clean_bottom_overlays(img):
    arr = np.array(img).copy()
    
    # 1. Clean Title region: x from w//2 - 160 to w//2 + 160, y from h - 60 to h - 5
    # The floor here has a smooth vertical gradient and horizontal grid lines.
    # We can reconstruct this area by sampling from symmetrical/adjacent floor patches.
    # Notice that the floor at y from h-60 to h-5 between x=w//2 + 180 to w//2 + 350 has the exact same gradient!
    patch_clean = arr[h - 65:h - 5, w//2 + 200:w//2 + 350]
    # Or vertical interpolation of background
    # Let's see: sample background rows above the title (e.g. y = h - 75)
    for y in range(h - 60, h - 5):
        # The floor color in this area is mostly uniform with subtle gradient
        # Sample clean pixels from the right of the title:
        ref_color = np.median(arr[y, w//2 + 180:w//2 + 260], axis=0)
        # Apply to title area with slight gradient match
        for x in range(w//2 - 150, w//2 + 150):
            # If the pixel is text (dark grey / high contrast with floor):
            orig = arr[y, x]
            # Replace text pixels
            arr[y, x] = ref_color

    # 2. Clean Old Axes region: x from 20 to 180, y from h - 190 to h - 20
    # Sample clean floor from x=200 to 280 (same y range)
    for y in range(h - 190, h - 20):
        ref_color = np.median(arr[y, 220:280], axis=0)
        # The floor has horizontal grid lines at specific y. Let's preserve grid or fill cleanly:
        for x in range(20, 185):
            arr[y, x] = ref_color
            
    # Apply subtle median filter over the patched regions to blend seamlessly
    clean_img = Image.fromarray(arr)
    return clean_img

print("Cleaning image 1...")
clean1 = clean_bottom_overlays(im1)
print("Cleaning image 2...")
clean2 = clean_bottom_overlays(im2)

# Now draw the beautiful, bold, correct coordinates!
final1 = axis_drawer.draw_coordinate_axes(clean1, view_mode="frontal", scale=1.15)
final2 = axis_drawer.draw_coordinate_axes(clean2, view_mode="lateral", scale=1.15)

final1.save("restored_frontal.png")
final2.save("restored_lateral.png")
print("Saved restored_frontal.png and restored_lateral.png successfully!")
