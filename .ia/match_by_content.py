import os
import re
from PIL import Image

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\clonar\Productos"
main_prod_dir = os.path.join(prod_dir, "Productos en Productos")

# We can compare images by resizing them to 10x10 and comparing pixel averages (average hashing)
def get_image_signature(img_path):
    try:
        with Image.open(img_path) as img:
            # Convert to grayscale and resize to 16x16
            img = img.convert('L').resize((16, 16), Image.Resampling.BILINEAR)
            pixels = list(img.getdata())
            avg = sum(pixels) / len(pixels)
            # Create a binary string signature based on average
            sig = "".join(["1" if p > avg else "0" for p in pixels])
            return sig
    except Exception as e:
        return None

# Get signatures of all imgi_ files in Productos en Productos
print("Analyzing main images in 'Productos en Productos'...")
main_signatures = {}
for f in os.listdir(main_prod_dir):
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')):
        img_path = os.path.join(main_prod_dir, f)
        sig = get_image_signature(img_path)
        if sig:
            # Extract number from imgi_XX_
            match = re.match(r'imgi_(\d+)_', f)
            idx = int(match.group(1)) if match else f
            main_signatures[f] = (idx, sig)

print(f"Loaded {len(main_signatures)} main images.")

# Get signatures of all subfolder files
print("\nAnalyzing subfolder images...")
subfolder_signatures = []
for root, dirs, files in os.walk(prod_dir):
    if "Productos en Productos" in root or "Descripcion de los productos" in root:
        continue
    for f in files:
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')) and 'guia visual' not in f.lower():
            img_path = os.path.join(root, f)
            sig = get_image_signature(img_path)
            if sig:
                rel = os.path.relpath(img_path, prod_dir)
                subfolder_signatures.append((f, rel, sig))

print(f"Loaded {len(subfolder_signatures)} subfolder images.")

# Match them by checking signature Hamming distance (number of differing bits)
# A distance <= 12 (out of 256 bits) is a very strong match
def hamming_distance(s1, s2):
    return sum(c1 != c2 for c1, c2 in zip(s1, s2))

print("\nMATCHING RESULTS BY VISUAL SIGNATURE:")
matches = {}
for main_name, (idx, main_sig) in sorted(main_signatures.items(), key=lambda x: x[1][0]):
    best_dist = 999
    best_match = None
    
    for f, rel, sub_sig in subfolder_signatures:
        dist = hamming_distance(main_sig, sub_sig)
        if dist < best_dist:
            best_dist = dist
            best_match = rel
            
    if best_dist <= 20: # threshold for visual match
        print(f"imgi_{idx:<2} ({main_name[:20]}...)  <--->  {best_match:<50} (dist: {best_dist})")
        matches[idx] = best_match
    else:
        print(f"imgi_{idx:<2} ({main_name[:20]}...)  <--->  NO VISUAL MATCH (best dist: {best_dist})")
