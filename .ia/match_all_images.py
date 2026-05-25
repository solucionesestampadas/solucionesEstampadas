import os
import re

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\clonar\Productos"
main_prod_dir = os.path.join(prod_dir, "Productos en Productos")

def extract_wix_hash(filename):
    match = re.search(r'a455af_([0-9a-fA-F]{32})', filename)
    if match:
        return match.group(1).lower()
    return None

# Scan main files
main_files = {}
for f in os.listdir(main_prod_dir):
    h = extract_wix_hash(f)
    if h:
        main_files[h] = f

# Scan subfolder files
subfolder_files = {}
for root, dirs, files in os.walk(prod_dir):
    if "Productos en Productos" in root or "Descripcion de los productos" in root:
        continue
    for f in files:
        if f.endswith('.txt'):
            continue
        h = extract_wix_hash(f)
        if h:
            rel = os.path.relpath(os.path.join(root, f), prod_dir)
            subfolder_files[h] = (f, rel)

print("MAPPING MAIN IMAGES TO SUBFOLDERS:")
matches = 0
unmatched = []
for h, main_file in sorted(main_files.items(), key=lambda x: x[1]):
    if h in subfolder_files:
        sub_name, sub_rel = subfolder_files[h]
        print(f"{main_file} -> {sub_rel}")
        matches += 1
    else:
        unmatched.append(main_file)

print(f"\nTotal main files: {len(main_files)}")
print(f"Matched: {matches}")
print(f"Unmatched: {len(unmatched)}")
for u in unmatched:
    print(f"  - {u}")
