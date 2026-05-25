import os
import re
from PIL import Image

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\clonar\Productos"
main_prod_dir = os.path.join(prod_dir, "Productos en Productos")

def get_image_signature(img_path):
    try:
        with Image.open(img_path) as img:
            img = img.convert('L').resize((16, 16), Image.Resampling.BILINEAR)
            pixels = list(img.getdata())
            avg = sum(pixels) / len(pixels)
            return "".join(["1" if p > avg else "0" for p in pixels])
    except Exception:
        return None

# Load main image signatures
main_sigs = {}
for f in os.listdir(main_prod_dir):
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')):
        sig = get_image_signature(os.path.join(main_prod_dir, f))
        if sig:
            main_sigs[f] = sig

# Group subfolder images by product folder
product_images = {}
for root, dirs, files in os.walk(prod_dir):
    if "Productos en Productos" in root or "Descripcion de los productos" in root:
        continue
    # Leaf product folders
    images = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')) and 'guia visual' not in f.lower()]
    if images:
        folder_name = os.path.basename(root)
        product_images[folder_name] = []
        for img in images:
            img_path = os.path.join(root, img)
            sig = get_image_signature(img_path)
            if sig:
                product_images[folder_name].append((img, sig))

def hamming_distance(s1, s2):
    return sum(c1 != c2 for c1, c2 in zip(s1, s2))

print("EXACT VISUAL MAPPING OF IMGI_ FILES TO PRODUCT FOLDERS:")
print("=" * 80)
# We will match each unique imgi_ file to the product folder that has the visually closest image
unique_imgis = {}
for f in sorted(os.listdir(main_prod_dir)):
    match = re.match(r'imgi_(\d+)_', f)
    if match:
        idx = int(match.group(1))
        if idx not in unique_imgis:
            unique_imgis[idx] = f

for idx in sorted(unique_imgis.keys()):
    img_name = unique_imgis[idx]
    main_sig = main_sigs[img_name]
    
    # Find the best matching product folder
    best_folder = None
    best_dist = 999
    best_file = None
    
    for folder, imgs in product_images.items():
        for f, sig in imgs:
            dist = hamming_distance(main_sig, sig)
            if dist < best_dist:
                best_dist = dist
                best_folder = folder
                best_file = f
                
    print(f"imgi_{idx:<2} ({img_name[:15]}...) -> Folder: {best_folder:<40} (file: {best_file[:20]}..., dist: {best_dist})")
