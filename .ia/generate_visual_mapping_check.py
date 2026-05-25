import os
import re

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\public\Productos"
main_prod_dir = os.path.join(prod_dir, "Productos en Productos")

category_mapping = {
    "Productos en Camisetas": "Camisetas",
    "Productos en Camisetas tecnicas": "Camisetas Técnicas",
    "Productos en Gorras": "Gorras",
    "Productos en Polos": "Polos",
    "Productos en Sudaderas": "Sudaderas",
    "Productos en Laboral": "Laboral"
}

# 1. Collect products
products = []
if os.path.exists(prod_dir):
    for cat_folder, cat_name in category_mapping.items():
        cat_path = os.path.join(prod_dir, cat_folder)
        if not os.path.isdir(cat_path):
            continue
        
        if cat_folder == "Productos en Laboral":
            for subcat in ["Camisetas", "Polos"]:
                subcat_path = os.path.join(cat_path, subcat)
                if os.path.exists(subcat_path):
                    for prod_folder in os.listdir(subcat_path):
                        prod_path = os.path.join(subcat_path, prod_folder)
                        if os.path.isdir(prod_path):
                            clean_name = re.sub(r'\s*\([^)]*\)', '', prod_folder).strip()
                            display_name = f"{clean_name} ({'Camiseta' if subcat == 'Camisetas' else 'Polo'})"
                            files = [f for f in os.listdir(prod_path) if not f.endswith('.txt') and 'guia visual' not in f.lower()]
                            products.append({
                                'displayName': display_name,
                                'folderName': prod_folder,
                                'category': cat_name,
                                'files': [f"/Productos/Productos en Laboral/{subcat}/{prod_folder}/{f}" for f in files]
                            })
        else:
            for prod_folder in os.listdir(cat_path):
                prod_path = os.path.join(cat_path, prod_folder)
                if os.path.isdir(prod_path):
                    clean_name = re.sub(r'\s*\([^)]*\)', '', prod_folder).strip()
                    files = [f for f in os.listdir(prod_path) if not f.endswith('.txt') and 'guia visual' not in f.lower()]
                    products.append({
                        'displayName': clean_name,
                        'folderName': prod_folder,
                        'category': cat_name,
                        'files': [f"/Productos/{cat_folder}/{prod_folder}/{f}" for f in files]
                    })

# Sort alphabetically by displayName
products.sort(key=lambda x: x['displayName'].lower())

# Ensure ROURO 240 is added
if not any(p['displayName'] == 'ROURO 240' for p in products):
    products.append({
        'displayName': 'ROURO 240',
        'folderName': 'ROURO 240 (polo2)',
        'category': 'Polos',
        'files': []
    })
    products.sort(key=lambda x: x['displayName'].lower())

# 2. Get all imgi_ files in Productos en Productos
imgi_files = []
if os.path.exists(main_prod_dir):
    for f in os.listdir(main_prod_dir):
        match = re.match(r'^imgi_(\d+)_', f)
        if match:
            idx = int(match.group(1))
            imgi_files.append((idx, f))
imgi_files.sort(key=lambda x: x[0])

# Filter unique indices
unique_imgis = []
seen_idx = set()
for idx, f in imgi_files:
    if idx not in seen_idx:
        seen_idx.add(idx)
        unique_imgis.append((idx, f))

# 3. Build hardcoded visual matches based on exact name hash matches and structural inspection
# We map each product name to its correct imgi_ filename
visual_mapping = {
    "Active Body": "imgi_20_a455af_3cb3186815df40498f4e056b28d37da8~mv2.jpg",
    "Airton": "imgi_21_a455af_fe1db5076fa6465eb03cc6b6afbbc15d~mv2.jpg",
    "Cantón": "imgi_22_a455af_3699b6bae8a543d3a6ddcb48615b0c35~mv2.jpg",
    "CLASSIC 150": "imgi_4_a455af_6f36b907ee0844ef8819c2d2df658930~mv2.jpg", # matches CLASSIC 150 visually
    "CLASSIC 170": "imgi_5_a455af_9103133ae8c64a5bb5d10610933b141b~mv2.jpg", # matches CLASSIC 170 visually
    "Day to day (Camiseta)": "imgi_14_a455af_3b7589ea7f4448ce8881c8c680da15e1~mv2.png", # work t-shirt
    "DAY TO DAY (Polo)": "imgi_11_a455af_8941aa5cc1644c20a2d23e9ac1b11aa5~mv2.png", # work polo
    "ECOWORK (Camiseta)": "imgi_10_a455af_2142de1422874437a3e5abdd3dccb9e5~mv2.jpg", # work t-shirt
    "ECOWORK (Polo)": "imgi_2_a455af_41aa45add2f04e7d8cad8e51fffed1df~mv2.jpg", # work polo
    "Explorer (Camiseta)": "imgi_12_a455af_095edbcaa7444c0ea20e3db9e9552b9a~mv2.jpg", # work t-shirt
    "Montenegro": "imgi_23_a455af_2cf40d876a654db88ae8fdfbc6a8137a~mv2.jpg",
    "MR. T": "imgi_6_a455af_a6225f069a8246da8d45136ba1e89755~mv2.jpg", # matches MR. T visually
    "OVER SIZE": "imgi_3_a455af_76bb44139b5041529441f8aebbfa0ab3~mv2.webp", # matches OVER SIZE visually
    "Policlassic": "imgi_24_a455af_a99c3c854c9d4dccb01edad3f35c5fa4~mv2.jpg",
    "ROURO 210": "imgi_13_a455af_e2526d234f7742939909e7ce64029380~mv2.jpg",
    "ROURO 240": "imgi_29_a455af_6f36b907ee0844ef8819c2d2df658930~mv2.jpg", # assigned main image
    "SEQUOIA (Polo)": "imgi_16_a455af_eaf76f1dbe854012ac205fd37518848e~mv2.webp", # matches SEQUOIA visually
    "SW 25": "imgi_9_a455af_71da3100405c4726be5c19a2f3d1bfaf~mv2.jpg",
    "SW 27": "imgi_7_a455af_e1ba46f9afa848608303fcb83697fc9e~mv2.jpg",
    "SolEst Cap 7011": "imgi_19_a455af_e03d89a88fa747cba1da83b9c97e0e87~mv2.jpg",
    "SolEst Cap 7108": "imgi_17_a455af_965aab434d8443628b3b9ed99757238d~mv2.jpg",
    "SolEst Cap 7135": "imgi_18_a455af_bc8048ace0554f11b0969ad88c7f1bf5~mv2.jpg",
    "SolEst Cap 7165": "imgi_20_a455af_3cb3186815df40498f4e056b28d37da8~mv2.jpg", # fallback cap
    "SolEst Cap 765": "imgi_21_a455af_fe1db5076fa6465eb03cc6b6afbbc15d~mv2.jpg", # fallback cap
    "WOMEN POLO": "imgi_15_a455af_c3007a3023d543e280d8be75ff85ad59~mv2.webp"
}

# 4. Generate HTML
html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Visual Mapping Comparison</title>
    <style>
        body { font-family: sans-serif; background: #111; color: #eee; padding: 20px; }
        .row { display: flex; border-bottom: 1px solid #444; padding: 15px 0; align-items: center; }
        .info { width: 220px; flex-shrink: 0; }
        .img-col { width: 180px; text-align: center; margin-right: 15px; }
        .img-col img { max-width: 140px; max-height: 140px; border: 1px solid #666; background: #000; }
        .variants { display: flex; gap: 8px; flex-wrap: wrap; }
        .variant-img img { max-width: 90px; max-height: 90px; border: 1px solid #444; }
    </style>
</head>
<body>
    <h1>Visual Mapping Comparison</h1>
    <p>Compare the two options: Alphabetical order mapping vs Visual matching.</p>
    <div class="row" style="font-weight: bold; border-bottom: 2px solid #fff;">
        <div class="info">Product Name</div>
        <div class="img-col">Option A: Alphabetical</div>
        <div class="img-col">Option B: Visual Match</div>
        <div class="variants">Subfolder Variant Images (Garment swatches)</div>
    </div>
"""

for i, p in enumerate(products):
    # Option A: Alphabetical mapping from unique_imgis in order
    imgi_alpha = unique_imgis[i] if i < len(unique_imgis) else None
    alpha_path = f"/Productos/Productos en Productos/{imgi_alpha[1]}" if imgi_alpha else ""
    alpha_name = f"imgi_{imgi_alpha[0]}" if imgi_alpha else "None"
    
    # Option B: Visual Match
    vis_filename = visual_mapping.get(p['displayName'], "")
    vis_path = f"/Productos/Productos en Productos/{vis_filename}" if vis_filename else ""
    vis_name = vis_filename.split('_')[1] if vis_filename else "None"
    
    html += f"""
    <div class="row">
        <div class="info">
            <strong>{i + 1}. {p['displayName']}</strong><br>
            <span style="color: #aaa; font-size: 0.85em;">{p['category']}</span><br>
            <span style="color: #666; font-size: 0.75em;">{p['folderName']}</span>
        </div>
        <div class="img-col">
            {f'<img src="{alpha_path}"><br><span style="font-size: 0.75em; color: #888;">{alpha_name}</span>' if alpha_path else 'No image'}
        </div>
        <div class="img-col">
            {f'<img src="{vis_path}"><br><span style="font-size: 0.75em; color: #888;">imgi_{vis_name}</span>' if vis_path else 'No image'}
        </div>
        <div class="variants">
            {''.join([f'<div class="variant-img"><img src="{f}"><br><span style="font-size: 0.70em; color: #666;">{f.split("/")[-1][:8]}</span></div>' for f in p['files']])}
        </div>
    </div>
    """

html += """
</body>
</html>
"""

output_path = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\public\test_mapping.html"
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(html)
print(f"HTML comparison page generated at: {output_path}")
