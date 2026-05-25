import os
import re
import math
from PIL import Image

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\clonar\Productos"
main_prod_dir = os.path.join(prod_dir, "Productos en Productos")

def get_image_features(img_path):
    try:
        with Image.open(img_path) as img:
            img_rgb = img.convert('RGB')
            
            # 1. Color Histogram (8 bins per channel -> 24 bins total)
            # Standard PIL histogram returns 256 bins * 3 channels = 768 elements.
            # We can reduce them to 8 bins per channel for simple color matching.
            pil_hist = img_rgb.histogram()
            r_hist = pil_hist[0:256]
            g_hist = pil_hist[256:512]
            b_hist = pil_hist[512:768]
            
            def reduce_bins(hist):
                bins = [0.0] * 8
                for i, val in enumerate(hist):
                    bins[i // 32] += val
                total = sum(bins)
                if total > 0:
                    bins = [v / total for v in bins]
                return bins
            
            hist_features = reduce_bins(r_hist) + reduce_bins(g_hist) + reduce_bins(b_hist)
            
            # 2. Resized thumbnail for structure comparison (16x16)
            img_thumb = img_rgb.resize((16, 16), Image.Resampling.BILINEAR)
            pixels = list(img_thumb.getdata()) # list of (R, G, B)
            # Normalize pixels
            pixels_norm = [(r/255.0, g/255.0, b/255.0) for r, g, b in pixels]
            
            return hist_features, pixels_norm
    except Exception as e:
        return None, None

# Load main image features
main_features = {}
for f in os.listdir(main_prod_dir):
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif')) and f.startswith('imgi_'):
        hist, pixels = get_image_features(os.path.join(main_prod_dir, f))
        if hist is not None:
            main_features[f] = (hist, pixels)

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
            hist, pixels = get_image_features(img_path)
            if hist is not None:
                subfolder_features[folder_name].append((img, hist, pixels))

def compare_features(feat1, feat2):
    hist1, pixels1 = feat1
    hist2, pixels2 = feat2
    
    # Histogram distance (sum of absolute differences)
    hist_dist = sum(abs(h1 - h2) for h1, h2 in zip(hist1, hist2))
    
    # MSE of pixels
    mse = 0.0
    for (r1, g1, b1), (r2, g2, b2) in zip(pixels1, pixels2):
        mse += (r1 - r2)**2 + (g1 - g2)**2 + (b1 - b2)**2
    mse /= len(pixels1) * 3.0
    
    # Combined score (lower is better)
    return mse + 0.15 * hist_dist

# Group duplicates in imgi_ files
unique_imgis = {}
for f in sorted(os.listdir(main_prod_dir)):
    match = re.match(r'imgi_(\d+)_', f)
    if match:
        idx = int(match.group(1))
        if idx not in unique_imgis:
            unique_imgis[idx] = f

print(f"Loaded {len(main_features)} main images, {len(unique_imgis)} unique indices.")
print(f"Loaded variant images for {len(subfolder_features)} product folders.")
print("=" * 100)

for idx in sorted(unique_imgis.keys()):
    img_name = unique_imgis[idx]
    main_feat = main_features[img_name]
    
    scores = []
    for folder, imgs in subfolder_features.items():
        best_img_score = 999.0
        best_img_name = None
        for f, hist, pixels in imgs:
            score = compare_features(main_feat, (hist, pixels))
            if score < best_img_score:
                best_img_score = score
                best_img_name = f
        scores.append((folder, best_img_name, best_img_score))
        
    scores.sort(key=lambda x: x[2])
    
    print(f"imgi_{idx:<2} ({img_name[:15]}...) matches:")
    for i in range(min(2, len(scores))):
        folder, filename, score = scores[i]
        print(f"  {i+1}. {folder:<35} | score: {score:.5f} | file: {filename[:20]}")
