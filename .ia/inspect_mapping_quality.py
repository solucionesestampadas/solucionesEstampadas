import os
import re
import numpy as np
from PIL import Image

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\clonar\Productos"
main_prod_dir = os.path.join(prod_dir, "Productos en Productos")

def get_image_features(img_path):
    try:
        with Image.open(img_path) as img:
            # Convert to RGB
            img_rgb = img.convert('RGB')
            
            # 1. Color Histogram (8 bins per channel -> 512 features)
            hist = img_rgb.histogram()
            # Normalize histogram
            hist = np.array(hist, dtype=np.float32)
            hist_sum = hist.sum()
            if hist_sum > 0:
                hist /= hist_sum
                
            # 2. Resized thumbnail for structure comparison
            img_thumb = img_rgb.resize((32, 32), Image.Resampling.BILINEAR)
            thumb_pixels = np.array(img_thumb, dtype=np.float32) / 255.0
            
            return hist, thumb_pixels
    except Exception as e:
        # print(f"Error loading {img_path}: {e}")
        return None, None

# Load main image features
main_features = {}
for f in os.listdir(main_prod_dir):
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')) and f.startswith('imgi_'):
        hist, thumb = get_image_features(os.path.join(main_prod_dir, f))
        if hist is not None:
            main_features[f] = (hist, thumb)

# Load subfolder image features
subfolder_features = {}
for root, dirs, files in os.walk(prod_dir):
    if "Productos en Productos" in root or "Descripcion" in root:
        continue
    images = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')) and 'guia visual' not in f.lower() and 'paleta' not in f.lower()]
    if images:
        folder_name = os.path.basename(root)
        subfolder_features[folder_name] = []
        for img in images:
            img_path = os.path.join(root, img)
            hist, thumb = get_image_features(img_path)
            if hist is not None:
                subfolder_features[folder_name].append((img, hist, thumb))

def compare_features(feat1, feat2):
    hist1, thumb1 = feat1
    hist2, thumb2 = feat2
    
    # Histogram intersection distance (lower is better, 0 is identical, max is 2)
    hist_dist = np.sum(np.abs(hist1 - hist2))
    
    # MSE of thumbnails
    mse = np.mean((thumb1 - thumb2) ** 2)
    
    # Combined score (lower is better)
    # We give high weight to structural MSE, and moderate weight to color histogram
    return mse + 0.1 * hist_dist

# Group duplicates in imgi_ files
unique_imgis = {}
for f in sorted(os.listdir(main_prod_dir)):
    match = re.match(r'imgi_(\d+)_', f)
    if match:
        idx = int(match.group(1))
        # Keep the first name seen for this index
        if idx not in unique_imgis:
            unique_imgis[idx] = f

print(f"Loaded {len(main_features)} main images, {len(unique_imgis)} unique indices.")
print(f"Loaded variant images for {len(subfolder_features)} product folders.")
print("=" * 100)

for idx in sorted(unique_imgis.keys()):
    img_name = unique_imgis[idx]
    main_feat = main_features[img_name]
    
    # Compare with all product folders
    scores = []
    for folder, imgs in subfolder_features.items():
        best_img_score = 999.0
        best_img_name = None
        for f, hist, thumb in imgs:
            score = compare_features(main_feat, (hist, thumb))
            if score < best_img_score:
                best_img_score = score
                best_img_name = f
        scores.append((folder, best_img_name, best_img_score))
        
    # Sort by score ascending (best matches first)
    scores.sort(key=lambda x: x[2])
    
    print(f"imgi_{idx:<2} ({img_name[:15]}...) matches:")
    for i in range(min(3, len(scores))):
        folder, filename, score = scores[i]
        print(f"  {i+1}. {folder:<35} | score: {score:.5f} | file: {filename[:20]}")
