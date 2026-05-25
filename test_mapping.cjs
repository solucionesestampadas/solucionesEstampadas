const fs = require('fs');
const path = require('path');

const prodDir = path.join(__dirname, 'public', 'Productos');
const mainProdDir = path.join(prodDir, 'Productos en Productos');

const categoryMapping = {
    "Productos en Camisetas": "Camisetas",
    "Productos en Camisetas tecnicas": "Camisetas Técnicas",
    "Productos en Gorras": "Gorras",
    "Productos en Polos": "Polos",
    "Productos en Sudaderas": "Sudaderas",
    "Productos en Laboral": "Laboral"
};

const products = [];
if (fs.existsSync(prodDir)) {
    const catFolders = fs.readdirSync(prodDir);
    for (const catFolder of catFolders) {
        const catPath = path.join(prodDir, catFolder);
        if (!fs.statSync(catPath).isDirectory()) continue;
        
        if (catFolder in categoryMapping) {
            const catName = categoryMapping[catFolder];
            if (catFolder === "Productos en Laboral") {
                for (const subcat of ["Camisetas", "Polos"]) {
                    const subcatPath = path.join(catPath, subcat);
                    if (fs.existsSync(subcatPath)) {
                        for (const prodFolder of fs.readdirSync(subcatPath)) {
                            const prodPath = path.join(subcatPath, prodFolder);
                            if (fs.statSync(prodPath).isDirectory()) {
                                const cleanName = prodFolder.replace(/\s*\([^)]*\)/g, '').trim();
                                const displayName = `${cleanName} (${subcat === "Camisetas" ? "Camiseta" : "Polo"})`;
                                const files = fs.readdirSync(prodPath).filter(f => !f.endsWith('.txt') && !f.toLowerCase().includes('guia visual'));
                                products.push({
                                    displayName,
                                    folderName: prodFolder,
                                    category: catName,
                                    files: files.map(f => `/Productos/Productos en Laboral/${subcat}/${prodFolder}/${f}`)
                                });
                            }
                        }
                    }
                }
            } else {
                for (const prodFolder of fs.readdirSync(catPath)) {
                    const prodPath = path.join(catPath, prodFolder);
                    if (fs.statSync(prodPath).isDirectory()) {
                        const cleanName = prodFolder.replace(/\s*\([^)]*\)/g, '').trim();
                        const files = fs.readdirSync(prodPath).filter(f => !f.endsWith('.txt') && !f.toLowerCase().includes('guia visual'));
                        products.push({
                            displayName: cleanName,
                            folderName: prodFolder,
                            category: catName,
                            files: files.map(f => `/Productos/${catFolder}/${prodFolder}/${f}`)
                        });
                    }
                }
            }
        }
    }
}

// Add ROURO 240
if (!products.some(p => p.displayName === 'ROURO 240')) {
    products.push({
        displayName: 'ROURO 240',
        folderName: 'ROURO 240 (polo2)',
        category: 'Polos',
        files: ['/Productos/Productos en Productos/imgi_29_a455af_6f36b907ee0844ef8819c2d2df658930~mv2.jpg']
    });
}

// Sort alphabetically
products.sort((a, b) => a.displayName.localeCompare(b.displayName, 'es', { sensitivity: 'base' }));

// Get imgi files and sort by numeric index
const imgiFiles = [];
if (fs.existsSync(mainProdDir)) {
    for (const f of fs.readdirSync(mainProdDir)) {
        const match = f.match(/^imgi_(\d+)_/);
        if (match) {
            imgiFiles.push({
                idx: parseInt(match[1], 10),
                filename: f
            });
        }
    }
}
imgiFiles.sort((a, b) => a.idx - b.idx);

const uniqueImgi = [];
const seenIdx = new Set();
for (const item of imgiFiles) {
    if (!seenIdx.has(item.idx)) {
        seenIdx.add(item.idx);
        uniqueImgi.push(item);
    }
}

// Create HTML
let html = `
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Visual Mapping Check</title>
    <style>
        body { font-family: sans-serif; background: #111; color: #eee; padding: 20px; }
        .row { display: flex; border-bottom: 1px solid #44; padding: 15px 0; align-items: center; }
        .info { width: 250px; flex-shrink: 0; }
        .img-col { width: 180px; text-align: center; }
        .img-col img { max-width: 150px; max-height: 150px; border: 1px solid #666; }
        .variants { display: flex; gap: 10px; flex-wrap: wrap; }
        .variant-img img { max-width: 100px; max-height: 100px; border: 1px solid #444; }
    </style>
</head>
<body>
    <h1>Visual Mapping Check</h1>
    <div class="row" style="font-weight: bold; border-bottom: 2px solid #fff;">
        <div class="info">Product Name</div>
        <div class="img-col">Wix imgi_ Image</div>
        <div class="variants">Subfolder Variant Images</div>
    </div>
`;

for (let i = 0; i < products.length; i++) {
    const p = products[i];
    const imgi = uniqueImgi[i];
    const imgiPath = imgi ? `/Productos/Productos en Productos/${imgi.filename}` : '';
    
    html += `
    <div class="row">
        <div class="info">
            <strong>${i + 1}. ${p.displayName}</strong><br>
            <span style="color: #aaa; font-size: 0.85em;">${p.category}</span>
        </div>
        <div class="img-col">
            ${imgiPath ? `<img src="${imgiPath}"><br><span style="font-size: 0.75em; color: #888;">imgi_${imgi.idx}</span>` : 'No main image'}
        </div>
        <div class="variants">
            ${p.files.map(f => `<div class="variant-img"><img src="${f}"><br><span style="font-size: 0.75em; color: #888;">${f.split('/').pop().substring(0, 10)}</span></div>`).join('')}
        </div>
    </div>
    `;
}

html += `
</body>
</html>
`;

fs.writeFileSync(path.join(__dirname, 'public', 'test_mapping.html'), html);
console.log('HTML mapping generated at: public/test_mapping.html');
