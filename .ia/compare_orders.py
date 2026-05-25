import os
import re

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\clonar\Productos"

# Map category folders
category_mapping = {
    "Productos en Camisetas": "Camisetas",
    "Productos en Camisetas tecnicas": "Camisetas Técnicas",
    "Productos en Gorras": "Gorras",
    "Productos en Polos": "Polos",
    "Productos en Sudaderas": "Sudaderas",
    "Productos en Laboral": "Laboral"
}

# 1. Get all product folders and sort them alphabetically by display name
products = []
for cat_folder, cat_name in category_mapping.items():
    cat_path = os.path.join(prod_dir, cat_folder)
    if not os.path.exists(cat_path):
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
                        products.append({
                            'display_name': display_name,
                            'folder_name': prod_folder,
                            'path': prod_path,
                            'category': cat_name
                        })
    else:
        for prod_folder in os.listdir(cat_path):
            prod_path = os.path.join(cat_path, prod_folder)
            if os.path.isdir(prod_path):
                clean_name = re.sub(r'\s*\([^)]*\)', '', prod_folder).strip()
                products.append({
                    'display_name': clean_name,
                    'folder_name': prod_folder,
                    'path': prod_path,
                    'category': cat_name
                })

# Sort alphabetically by display_name (Spanish locale sensitive, case-insensitive)
products.sort(key=lambda x: x['display_name'].lower())

# Add ROURO 240 if not present to match the wix folder (since it was empty)
has_rouro_240 = any(p['display_name'] == 'ROURO 240' for p in products)
if not has_rouro_240:
    # Let's find where ROURO 240 should be inserted
    products.append({
        'display_name': 'ROURO 240',
        'folder_name': 'ROURO 240 (polo2) [virtual]',
        'path': '',
        'category': 'Polos'
    })
    products.sort(key=lambda x: x['display_name'].lower())

# 2. Get all imgi_ files from Productos en Productos, sorted by their numeric index
main_prod_dir = os.path.join(prod_dir, "Productos en Productos")
imgi_files = []
if os.path.exists(main_prod_dir):
    for f in os.listdir(main_prod_dir):
        match = re.match(r'imgi_(\d+)_', f)
        if match:
            idx = int(match.group(1))
            imgi_files.append((idx, f))

# Sort by numeric index, and filter duplicates
imgi_files.sort(key=lambda x: x[0])
unique_imgi = []
seen_idx = set()
for idx, f in imgi_files:
    if idx not in seen_idx:
        seen_idx.add(idx)
        unique_imgi.append((idx, f))

# Print side-by-side comparison
print(f"Products Count: {len(products)}")
print(f"Unique imgi_ Files Count: {len(unique_imgi)}")
print("\nSIDE-BY-SIDE ALPHABETICAL VS IMGI ORDER:")
for i in range(max(len(products), len(unique_imgi))):
    prod_str = ""
    imgi_str = ""
    if i < len(products):
        p = products[i]
        prod_str = f"{i+1:2d}. {p['display_name']} ({p['category']})"
    if i < len(unique_imgi):
        idx, f = unique_imgi[i]
        imgi_str = f"imgi_{idx} -> {f}"
    print(f"{prod_str:<50} | {imgi_str}")
