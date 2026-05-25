import os
from PIL import Image

prod_dir = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\clonar\Productos"
output_file = r"c:\Users\javie\Documents\Proyectos\SolucionesEstampadas\solucionesEstampadas\.ia\image_report.txt"

with open(output_file, 'w', encoding='utf-8') as out:
    out.write("PRODUCT IMAGES REPORT\n")
    out.write("=" * 80 + "\n")
    
    for root, dirs, files in os.walk(prod_dir):
        if "Descripcion de los productos" in root:
            continue
        # Sort files to be consistent
        files.sort()
        images = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.avif'))]
        if not images:
            continue
            
        rel_folder = os.path.relpath(root, prod_dir)
        out.write(f"\nFolder: {rel_folder}\n")
        out.write("-" * 40 + "\n")
        
        for img_name in images:
            img_path = os.path.join(root, img_name)
            size_kb = os.path.getsize(img_path) / 1024.0
            try:
                with Image.open(img_path) as img:
                    width, height = img.size
                    out.write(f"  - {img_name:<60} | {width:>4}x{height:<4} | {size_kb:>6.2f} KB | {img.format}\n")
            except Exception as e:
                out.write(f"  - {img_name:<60} | Error: {e}\n")

print("Report generated successfully at:", output_file)
