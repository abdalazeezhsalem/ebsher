// ===== Studio Canvas Constants & State =====
const CANVAS_SIZE = 500;
const HANDLE_SIZE = 8;

// Product printable safe zones and properties configurations
const PRODUCT_CONFIG = {
    TSHIRT: {
        name: 'T-Shirt',
        nameAr: 'تيشيرت',
        image: 'core/products/tshirt.png',
        basePrice: 89.99,
        colors: [
            { name: 'White', hex: '#FFFFFF' },
            { name: 'Black', hex: '#1a1a1a' },
            { name: 'Navy', hex: '#1e3a5f' },
            { name: 'Red', hex: '#dc2626' },
            { name: 'Gray', hex: '#6b7280' },
            { name: 'Green', hex: '#16a34a' }
        ],
        sizes: ['S', 'M', 'L', 'XL', 'XXL'],
        printArea: { x: 150, y: 120, width: 200, height: 250 }
    },
    MUG: {
        name: 'Mug',
        nameAr: 'كوب سيراميك',
        image: 'core/products/mug.png',
        basePrice: 39.99,
        colors: [
            { name: 'White', hex: '#FFFFFF' },
            { name: 'Black', hex: '#1a1a1a' },
            { name: 'Blue', hex: '#2563eb' },
            { name: 'Red', hex: '#dc2626' },
            { name: 'Pink', hex: '#ec4899' }
        ],
        sizes: ['Standard', 'Large'],
        printArea: { x: 120, y: 100, width: 260, height: 220 }
    },
    MEDAL: {
        name: 'Medal',
        nameAr: 'ميدالية التكريم',
        image: 'core/products/medal.png',
        basePrice: 74.99,
        colors: [
            { name: 'Gold', hex: '#d4a017' },
            { name: 'Silver', hex: '#c0c0c0' },
            { name: 'Bronze', hex: '#cd7f32' }
        ],
        sizes: ['Small', 'Standard', 'Large'],
        printArea: { x: 150, y: 230, width: 200, height: 200 }
    },
    BAG: {
        name: 'Bag',
        nameAr: 'حقيبة قماشية',
        image: 'core/products/bag.png',
        basePrice: 49.99,
        colors: [
            { name: 'Natural', hex: '#f5f0e8' },
            { name: 'Black', hex: '#1a1a1a' },
            { name: 'Navy', hex: '#1e3a5f' },
            { name: 'Red', hex: '#dc2626' },
            { name: 'Green', hex: '#16a34a' }
        ],
        sizes: ['Standard', 'Large'],
        printArea: { x: 130, y: 160, width: 240, height: 220 }
    }
};

let currentProduct = defaultCategory || 'TSHIRT';
let currentColor = PRODUCT_CONFIG[currentProduct].colors[0].hex;
let currentSize = PRODUCT_CONFIG[currentProduct].sizes[0];
let elements = [];
let selectedElementId = null;
let quantity = 1;

let isBold = false;
let isItalic = false;

// Last uploaded logo details for AI background removal
let lastUploadedLogoUrl = null;

// Canvas DOM Elements
let canvas, ctx;
let previewCanvas, previewCtx;
let productImageObj = null;
let isProductImageLoaded = false;

// Offscreen canvases for high-fidelity composition
let offscreenCanvas = null, offscreenCtx = null;
let designCanvas = null, designCtx = null;
let warpedCanvas = null, warpedCtx = null;

// Drag state tracking
let dragState = null;

// ===== Init Canvas & UI =====
window.addEventListener('DOMContentLoaded', () => {
    canvas = document.getElementById('design-canvas');
    ctx = canvas.getContext('2d');

    previewCanvas = document.getElementById('preview-canvas');
    previewCtx = previewCanvas.getContext('2d');

    // Initialize offscreen canvases
    offscreenCanvas = document.createElement('canvas');
    offscreenCanvas.width = CANVAS_SIZE;
    offscreenCanvas.height = CANVAS_SIZE;
    offscreenCtx = offscreenCanvas.getContext('2d');

    designCanvas = document.createElement('canvas');
    designCanvas.width = CANVAS_SIZE;
    designCanvas.height = CANVAS_SIZE;
    designCtx = designCanvas.getContext('2d');

    warpedCanvas = document.createElement('canvas');
    warpedCanvas.width = CANVAS_SIZE;
    warpedCanvas.height = CANVAS_SIZE;
    warpedCtx = warpedCanvas.getContext('2d');

    // Load initial product body image
    loadProductImage();

    // Swatches and size triggers
    renderColorSwatches();
    renderSizes();
    updatePrices();

    // Add Canvas Event Listeners
    canvas.addEventListener('mousedown', handleMouseDown);
    canvas.addEventListener('mousemove', handleMouseMove);
    canvas.addEventListener('mouseup', handleMouseUp);
    canvas.addEventListener('mouseleave', handleMouseUp);
    
    // Eyedropper custom color picker triggers on canvas double-click
    canvas.addEventListener('dblclick', handleCanvasDoubleClick);

    // Keyboard handlers (Backspace/Delete to remove element)
    window.addEventListener('keydown', handleKeyDown);

    // Draw Loop
    requestAnimationFrame(drawLoop);
});

function loadProductImage() {
    isProductImageLoaded = false;
    productImageObj = new Image();
    productImageObj.crossOrigin = 'anonymous';
    productImageObj.src = staticBaseUrl + PRODUCT_CONFIG[currentProduct].image;
    productImageObj.onload = () => {
        isProductImageLoaded = true;
    };
}

// ===== Category / Colors / Sizes Handlers =====
function changeProduct(category) {
    if (currentProduct === category) return;
    
    // Remove active styles on old category button
    document.getElementById(`btn-prod-${currentProduct}`).className = "p-2 rounded-xl border border-brand-border bg-white/5 text-white/70 text-center hover:bg-white/10 transition-all cursor-pointer";
    
    currentProduct = category;
    
    // Set active styles on new category button
    document.getElementById(`btn-prod-${currentProduct}`).className = "p-2 rounded-xl border border-brand-purple bg-brand-purple/10 text-white text-center hover:bg-brand-purple/20 transition-all cursor-pointer";

    // Reset properties
    currentColor = PRODUCT_CONFIG[currentProduct].colors[0].hex;
    currentSize = PRODUCT_CONFIG[currentProduct].sizes[0];

    loadProductImage();
    renderColorSwatches();
    renderSizes();
    
    // Clamp all existing elements to the new printable safe boundaries immediately
    clampAllElements();
    
    selectedElementId = null;
    hidePropertiesPanel();
    updatePrices();
}

function renderColorSwatches() {
    const container = document.getElementById('color-picker-container');
    container.innerHTML = '';
    const config = PRODUCT_CONFIG[currentProduct];
    
    config.colors.forEach(c => {
        const btn = document.createElement('button');
        btn.onclick = () => selectColor(c.hex);
        btn.className = `w-6 h-6 rounded-full border cursor-pointer transition-all ${currentColor === c.hex ? 'border-brand-purple ring-2 ring-brand-purple/35 scale-110' : 'border-white/20'}`;
        btn.style.backgroundColor = c.hex;
        btn.title = c.name;
        container.appendChild(btn);
    });
}

function selectColor(hex) {
    currentColor = hex;
    renderColorSwatches();
}

function renderSizes() {
    const container = document.getElementById('size-picker-container');
    container.innerHTML = '';
    const config = PRODUCT_CONFIG[currentProduct];

    config.sizes.forEach(sz => {
        const btn = document.createElement('button');
        btn.onclick = () => selectSize(sz);
        btn.className = `px-3 py-1 text-xs font-semibold rounded-lg border transition-all cursor-pointer ${currentSize === sz ? 'bg-brand-purple text-white border-brand-purple' : 'bg-white/5 border-brand-border text-white/70 hover:bg-white/10'}`;
        btn.textContent = sz;
        container.appendChild(btn);
    });
}

function selectSize(sz) {
    currentSize = sz;
    renderSizes();
    updatePrices();
}

// ===== Element Add/Delete =====
function addTextElement() {
    const textInput = document.getElementById('text-string-input');
    const textStr = textInput.value.trim();
    if (!textStr) return;

    const fontFamily = document.getElementById('font-family-select').value;
    const fontColor = document.getElementById('text-color-input').value;
    const fontSize = 24;

    const pa = PRODUCT_CONFIG[currentProduct].printArea;
    const fontStyle = isItalic ? 'italic' : 'normal';
    const fontWeight = isBold ? 'bold' : 'normal';

    // Measure approximate width/height in 2D context
    ctx.font = `${fontStyle} ${fontWeight} ${fontSize}px ${fontFamily}`;
    const textWidth = ctx.measureText(textStr).width;
    const textHeight = fontSize * 1.2;

    const newEl = {
        id: 'txt_' + Date.now(),
        type: 'text',
        text: textStr,
        fontFamily: fontFamily,
        fontColor: fontColor,
        fontSize: fontSize,
        fontStyle: fontStyle,
        fontWeight: fontWeight,
        rotation: 0,
        width: textWidth,
        height: textHeight,
        x: Math.round(pa.x + (pa.width - textWidth) / 2),
        y: Math.round(pa.y + (pa.height - textHeight) / 2)
    };

    // Clamp coordinates initially
    clampElement(newEl);

    elements.push(newEl);
    selectedElementId = newEl.id;
    textInput.value = '';
    
    showPropertiesPanel(newEl);
    updatePrices();
}

function deleteSelectedElement() {
    if (!selectedElementId) return;
    elements = elements.filter(el => el.id !== selectedElementId);
    selectedElementId = null;
    hidePropertiesPanel();
    updatePrices();
}

// ===== printable area boundary clamping =====
function clampElement(el) {
    const pa = PRODUCT_CONFIG[currentProduct].printArea;
    
    // 1. Clamp dimensions to max printable bounds
    el.width = Math.min(pa.width, Math.max(15, el.width));
    el.height = Math.min(pa.height, Math.max(15, el.height));
    
    // 2. Clamp positions to keep elements strictly inside safe zone
    el.x = Math.max(pa.x, Math.min(pa.x + pa.width - el.width, el.x));
    el.y = Math.max(pa.y, Math.min(pa.y + pa.height - el.height, el.y));
}

function clampAllElements() {
    elements.forEach(el => clampElement(el));
}

// ===== Selection Properties Panel =====
function showPropertiesPanel(el) {
    const panel = document.getElementById('properties-panel');
    panel.classList.remove('hidden');

    document.getElementById('prop-title').textContent = el.type === 'text' ? '✦ نص محدد (Text Element)' : '◇ شعار محدد (Image Element)';
    document.getElementById('prop-slider-label').textContent = el.type === 'text' ? 'حجم الخط (Font Size)' : 'الحجم (Scale)';
    
    const rangeInput = document.getElementById('prop-size-range');
    if (el.type === 'text') {
        rangeInput.min = 12;
        rangeInput.max = 72;
        rangeInput.value = el.fontSize;
        document.getElementById('prop-slider-val').textContent = `${el.fontSize}px`;
    } else {
        rangeInput.min = 10;
        rangeInput.max = 200;
        // Scale ratio base on original size
        const scaleVal = Math.round((el.width / (el.naturalWidth || 100)) * 100);
        rangeInput.value = scaleVal;
        document.getElementById('prop-slider-val').textContent = `${scaleVal}%`;
    }

    document.getElementById('prop-rot-range').value = el.rotation;
    document.getElementById('prop-rot-val').textContent = `${Math.round(el.rotation)}°`;
}

function hidePropertiesPanel() {
    document.getElementById('properties-panel').classList.add('hidden');
}

function handleSizeRangeInput(val) {
    if (!selectedElementId) return;
    const el = elements.find(e => e.id === selectedElementId);
    if (!el) return;

    if (el.type === 'text') {
        el.fontSize = parseInt(val);
        document.getElementById('prop-slider-val').textContent = `${el.fontSize}px`;
        // Recalculate dimensions
        ctx.font = `${el.fontStyle} ${el.fontWeight} ${el.fontSize}px ${el.fontFamily}`;
        el.width = ctx.measureText(el.text).width;
        el.height = el.fontSize * 1.2;
    } else {
        const natW = el.naturalWidth || 100;
        const natH = el.naturalHeight || 100;
        const ratio = natH / natW;
        
        el.width = Math.round((parseInt(val) / 100) * natW);
        el.height = Math.round(el.width * ratio);
        document.getElementById('prop-slider-val').textContent = `${val}%`;
    }

    clampElement(el);
}

function handleRotRangeInput(val) {
    if (!selectedElementId) return;
    const el = elements.find(e => e.id === selectedElementId);
    if (!el) return;

    el.rotation = parseFloat(val);
    document.getElementById('prop-rot-val').textContent = `${Math.round(el.rotation)}°`;
}

function adjustRotation(amount) {
    if (!selectedElementId) return;
    const el = elements.find(e => e.id === selectedElementId);
    if (!el) return;

    let rot = el.rotation + amount;
    if (rot > 180) rot -= 360;
    if (rot < -180) rot += 360;
    
    el.rotation = rot;
    document.getElementById('prop-rot-range').value = rot;
    document.getElementById('prop-rot-val').textContent = `${Math.round(rot)}°`;
}

function alignElementCenter(axis) {
    if (!selectedElementId) return;
    const el = elements.find(e => e.id === selectedElementId);
    if (!el) return;

    const pa = PRODUCT_CONFIG[currentProduct].printArea;

    if (axis === 'horizontal') {
        el.x = Math.round(pa.x + (pa.width - el.width) / 2);
    } else if (axis === 'vertical') {
        el.y = Math.round(pa.y + (pa.height - el.height) / 2);
    }

    clampElement(el);
}

// ===== UI Controls Toggles =====
function switchTab(tab) {
    const textBtn = document.getElementById('tab-text-btn');
    const imgBtn = document.getElementById('tab-image-btn');
    const textPanel = document.getElementById('panel-text');
    const imgPanel = document.getElementById('panel-image');

    if (tab === 'text') {
        textBtn.className = "flex-1 py-1.5 rounded-lg text-xs font-bold transition-all bg-brand-purple text-white cursor-pointer";
        imgBtn.className = "flex-1 py-1.5 rounded-lg text-xs font-bold transition-all text-white/50 hover:text-white/80 cursor-pointer";
        textPanel.classList.remove('hidden');
        imgPanel.classList.add('hidden');
    } else {
        imgBtn.className = "flex-1 py-1.5 rounded-lg text-xs font-bold transition-all bg-brand-purple text-white cursor-pointer";
        textBtn.className = "flex-1 py-1.5 rounded-lg text-xs font-bold transition-all text-white/50 hover:text-white/80 cursor-pointer";
        imgPanel.classList.remove('hidden');
        textPanel.classList.add('hidden');
    }
}

function toggleBold() {
    isBold = !isBold;
    const btn = document.getElementById('btn-font-bold');
    btn.className = isBold 
        ? "w-7 h-7 rounded bg-brand-purple text-white border-brand-purple text-xs font-bold flex items-center justify-center cursor-pointer shadow shadow-brand-purple/20"
        : "w-7 h-7 rounded bg-white/5 border border-brand-border text-xs font-bold flex items-center justify-center cursor-pointer transition-all hover:bg-white/10";
}

function toggleItalic() {
    isItalic = !isItalic;
    const btn = document.getElementById('btn-font-italic');
    btn.className = isItalic
        ? "w-7 h-7 rounded bg-brand-purple text-white border-brand-purple text-xs italic flex items-center justify-center cursor-pointer shadow shadow-brand-purple/20"
        : "w-7 h-7 rounded bg-white/5 border border-brand-border text-xs italic flex items-center justify-center cursor-pointer transition-all hover:bg-white/10";
}

// Color input Hex tag sync
document.getElementById('text-color-input').addEventListener('input', (e) => {
    document.getElementById('text-color-hex').textContent = e.target.value.toUpperCase();
});

// ===== AJAX Uploads and Quality Auditing =====
function triggerFileSelect() {
    document.getElementById('logo-file-input').click();
}

async function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    const idle = document.getElementById('dropzone-idle');
    const loading = document.getElementById('dropzone-loading');
    const auditBanner = document.getElementById('quality-audit-banner');
    const aiCard = document.getElementById('ai-remover-card');

    idle.classList.add('hidden');
    loading.classList.remove('hidden');
    auditBanner.classList.add('hidden');
    aiCard.classList.add('hidden');

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(uploadUrl, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken
            },
            body: formData
        });

        const result = await response.json();
        
        if (response.ok && result.success) {
            lastUploadedLogoUrl = result.url;
            
            // Show Quality Audit results
            const audit = result.audit;
            renderQualityAudit(audit);
            
            // Create Image DesignElement
            const img = new Image();
            img.crossOrigin = 'anonymous';
            img.onload = () => {
                const maxDim = 120;
                let w = img.naturalWidth;
                let h = img.naturalHeight;
                if (w > maxDim || h > maxDim) {
                    const scale = maxDim / Math.max(w, h);
                    w = Math.round(w * scale);
                    h = Math.round(h * scale);
                }

                const pa = PRODUCT_CONFIG[currentProduct].printArea;
                const newEl = {
                    id: 'img_' + Date.now(),
                    type: 'image',
                    imageUrl: result.url,
                    imageElement: img,
                    rotation: 0,
                    width: w,
                    height: h,
                    naturalWidth: img.naturalWidth,
                    naturalHeight: img.naturalHeight,
                    x: Math.round(pa.x + (pa.width - w) / 2),
                    y: Math.round(pa.y + (pa.height - h) / 2)
                };

                clampElement(newEl);
                elements.push(newEl);
                selectedElementId = newEl.id;
                showPropertiesPanel(newEl);
                updatePrices();
            };
            img.src = result.url;

            // Show AI background remover
            aiCard.classList.remove('hidden');
        } else {
            throw new Error(result.error || 'فشل رفع الشعار.');
        }
    } catch (err) {
        alert(err.message);
    } finally {
        idle.classList.remove('hidden');
        loading.classList.add('hidden');
        document.getElementById('logo-file-input').value = ''; // Reset
    }
}

function renderQualityAudit(audit) {
    const banner = document.getElementById('quality-audit-banner');
    banner.classList.remove('hidden');
    banner.innerHTML = '';

    if (audit.valid) {
        banner.className = "p-3 rounded-xl text-[11px] leading-relaxed bg-green-500/10 border border-green-500/20 text-green-400";
        let html = `<strong>✓ فحص جودة الشعار: ممتاز</strong><br>`;
        html += `الأبعاد: ${audit.width} × ${audit.height} بكسل | الوضوح: ${audit.sharpness}`;
        if (audit.warnings && audit.warnings.length > 0) {
            html += `<br><span class="text-amber-400 font-bold">تنبيه:</span> ` + audit.warnings.join(' ');
            banner.className = "p-3 rounded-xl text-[11px] leading-relaxed bg-amber-500/10 border border-amber-500/20 text-amber-400";
        }
        banner.innerHTML = html;
    } else {
        banner.className = "p-3 rounded-xl text-[11px] leading-relaxed bg-red-500/10 border border-red-500/20 text-red-400";
        let html = `<strong>⚠️ تحذير: جودة الشعار ضعيفة</strong><br>`;
        html += audit.warnings.join('<br>');
        banner.innerHTML = html;
    }
}

async function applyAiBackgroundRemoval() {
    if (!lastUploadedLogoUrl) return;

    const spinner = document.getElementById('ai-spinner');
    const btn = document.getElementById('ai-remove-btn');
    
    spinner.classList.remove('hidden');
    btn.disabled = true;

    try {
        const toleranceEl = document.getElementById('ai-tolerance-range');
        const toleranceVal = toleranceEl ? parseInt(toleranceEl.value) : 50;

        const response = await fetch(removeBgUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({
                imageUrl: lastUploadedLogoUrl,
                tolerance: toleranceVal
            })
        });

        const result = await response.json();
        if (response.ok && result.success) {
            // Replace image URL in elements
            elements.forEach(el => {
                if (el.type === 'image' && el.imageUrl === lastUploadedLogoUrl) {
                    el.imageUrl = result.url;
                    
                    const img = new Image();
                    img.crossOrigin = 'anonymous';
                    img.onload = () => {
                        el.imageElement = img;
                    };
                    img.src = result.url;
                }
            });
            
            lastUploadedLogoUrl = result.url;
            
            // Success indicator
            const card = document.getElementById('ai-remover-card');
            card.innerHTML = `
                <div class="text-[10px] font-bold text-green-400">✓ تم عزل الخلفية بنجاح بالذكاء الاصطناعي!</div>
                <p class="text-[9px] text-white/40">تم تحديث الشعار على لوحة التصميم وعزل الخلفيات.</p>
            `;
        } else {
            throw new Error(result.error || 'فشلت معالجة عزل الخلفية.');
        }
    } catch (err) {
        alert(err.message);
    } finally {
        spinner.classList.add('hidden');
        btn.disabled = false;
    }
}

// ===== Custom Eyedropper Solid Color removal =====
function handleCanvasDoubleClick(e) {
    if (!selectedElementId) return;
    const el = elements.find(elem => elem.id === selectedElementId);
    if (!el || el.type !== 'image' || !el.imageElement) return;

    const rect = canvas.getBoundingClientRect();
    const clickX = ((e.clientX - rect.left) / rect.width) * CANVAS_SIZE;
    const clickY = ((e.clientY - rect.top) / rect.height) * CANVAS_SIZE;

    // Check if clicked inside the element boundaries
    if (clickX >= el.x && clickX <= el.x + el.width && clickY >= el.y && clickY <= el.y + el.height) {
        // Extract coordinate relative to original image size
        const localX = Math.floor(((clickX - el.x) / el.width) * el.naturalWidth);
        const localY = Math.floor(((clickY - el.y) / el.height) * el.naturalHeight);

        // Draw image on temporary canvas to extract color
        const tempCanvas = document.createElement('canvas');
        tempCanvas.width = el.naturalWidth;
        tempCanvas.height = el.naturalHeight;
        const tempCtx = tempCanvas.getContext('2d');
        tempCtx.drawImage(el.imageElement, 0, 0);

        try {
            const pixel = tempCtx.getImageData(localX, localY, 1, 1).data;
            const targetR = pixel[0];
            const targetG = pixel[1];
            const targetB = pixel[2];
            const targetA = pixel[3];

            if (targetA === 0) return; // Already transparent

            // Chroma Key background color removal (Euclidean distance threshold: 45)
            const threshold = 45;
            const imgData = tempCtx.getImageData(0, 0, el.naturalWidth, el.naturalHeight);
            const data = imgData.data;

            for (let i = 0; i < data.length; i += 4) {
                const r = data[i];
                const g = data[i+1];
                const b = data[i+2];
                const a = data[i+3];

                if (a === 0) continue;

                const dist = Math.sqrt((r - targetR)**2 + (g - targetG)**2 + (b - targetB)**2);
                if (dist < threshold) {
                    data[i+3] = 0; // Make transparent
                }
            }

            tempCtx.putImageData(imgData, 0, 0);

            // Re-apply transparent data URL to image element
            const newImg = new Image();
            newImg.crossOrigin = 'anonymous';
            newImg.onload = () => {
                el.imageElement = newImg;
            };
            newImg.src = tempCanvas.toDataURL('image/png');
        } catch (err) {
            console.error('Failed chroma key color extraction:', err);
        }
    }
}

// ===== Mouse Event Listeners (Canvas Interaction) =====
function getMousePos(e) {
    const rect = canvas.getBoundingClientRect();
    return {
        x: ((e.clientX - rect.left) / rect.width) * CANVAS_SIZE,
        y: ((e.clientY - rect.top) / rect.height) * CANVAS_SIZE
    };
}

function hitTest(pos) {
    // Traverse elements in reverse order (topmost first)
    for (let i = elements.length - 1; i >= 0; i--) {
        const el = elements[i];
        if (pos.x >= el.x && pos.x <= el.x + el.width && pos.y >= el.y && pos.y <= el.y + el.height) {
            return el;
        }
    }
    return null;
}

function getSelectionHandle(pos) {
    if (!selectedElementId) return null;
    const el = elements.find(e => e.id === selectedElementId);
    if (!el) return null;

    const w = el.width;
    const h = el.height;
    
    // Check corner handles
    const corners = {
        tl: { x: el.x, y: el.y },
        tr: { x: el.x + w, y: el.y },
        bl: { x: el.x, y: el.y + h },
        br: { x: el.x + w, y: el.y + h }
    };

    for (const [key, pt] of Object.entries(corners)) {
        if (pos.x >= pt.x - HANDLE_SIZE/2 && pos.x <= pt.x + HANDLE_SIZE/2 &&
            pos.y >= pt.y - HANDLE_SIZE/2 && pos.y <= pt.y + HANDLE_SIZE/2) {
            return key;
        }
    }

    return null;
}

function handleMouseDown(e) {
    const pos = getMousePos(e);
    
    // Check handles first
    const handle = getSelectionHandle(pos);
    if (handle && selectedElementId) {
        const el = elements.find(elem => elem.id === selectedElementId);
        if (el) {
            dragState = {
                mode: 'resize',
                elementId: el.id,
                corner: handle,
                startX: pos.x,
                startY: pos.y,
                origX: el.x,
                origY: el.y,
                origW: el.width,
                origH: el.height
            };
            return;
        }
    }

    // Check body hit
    const hit = hitTest(pos);
    if (hit) {
        selectedElementId = hit.id;
        showPropertiesPanel(hit);
        
        // Check if shift is held for rotation
        if (e.shiftKey) {
            dragState = {
                mode: 'rotate',
                elementId: hit.id,
                startX: pos.x,
                startY: pos.y,
                origRotation: hit.rotation
            };
        } else {
            dragState = {
                mode: 'move',
                elementId: hit.id,
                startX: pos.x,
                startY: pos.y,
                origX: hit.x,
                origY: hit.y
            };
        }
    } else {
        selectedElementId = null;
        hidePropertiesPanel();
    }
}

function handleMouseMove(e) {
    if (!dragState) return;
    
    const pos = getMousePos(e);
    const dx = pos.x - dragState.startX;
    const dy = pos.y - dragState.startY;
    
    const el = elements.find(elem => elem.id === dragState.elementId);
    if (!el) return;

    if (dragState.mode === 'move') {
        el.x = dragState.origX + dx;
        el.y = dragState.origY + dy;
        clampElement(el);
    } else if (dragState.mode === 'resize') {
        const corner = dragState.corner;
        
        let newW = dragState.origW;
        let newH = dragState.origH;
        let newX = dragState.origX;
        let newY = dragState.origY;

        if (corner === 'br') {
            newW = dragState.origW + dx;
            newH = dragState.origH + dy;
        } else if (corner === 'bl') {
            newW = dragState.origW - dx;
            newH = dragState.origH + dy;
            newX = dragState.origX + dx;
        } else if (corner === 'tr') {
            newW = dragState.origW + dx;
            newH = dragState.origH - dy;
            newY = dragState.origY + dy;
        } else if (corner === 'tl') {
            newW = dragState.origW - dx;
            newH = dragState.origH - dy;
            newX = dragState.origX + dx;
            newY = dragState.origY + dy;
        }

        // Keep aspect ratio for images
        if (el.type === 'image') {
            const ratio = (el.naturalHeight || 100) / (el.naturalWidth || 100);
            newH = newW * ratio;
        }

        el.width = newW;
        el.height = newH;
        el.x = newX;
        el.y = newY;
        
        clampElement(el);
        
        // Update slider values
        showPropertiesPanel(el);
    } else if (dragState.mode === 'rotate') {
        const centerX = el.x + el.width / 2;
        const centerY = el.y + el.height / 2;
        const angle = Math.atan2(pos.y - centerY, pos.x - centerX);
        const startAngle = Math.atan2(dragState.startY - centerY, dragState.startX - centerX);
        let degrees = ((angle - startAngle) * 180 / Math.PI) + dragState.origRotation;
        
        // Snap to 15 degree intervals if shift is NOT held during drag
        if (!e.shiftKey) {
            degrees = Math.round(degrees / 15) * 15;
        }

        if (degrees > 180) degrees -= 360;
        if (degrees < -180) degrees += 360;

        el.rotation = degrees;
        document.getElementById('prop-rot-range').value = degrees;
        document.getElementById('prop-rot-val').textContent = `${Math.round(degrees)}°`;
    }
}

function handleMouseUp() {
    dragState = null;
}

function handleKeyDown(e) {
    if (selectedElementId && (e.key === 'Delete' || e.key === 'Backspace')) {
        const activeTag = document.activeElement.tagName.toLowerCase();
        if (activeTag === 'input' || activeTag === 'textarea' || activeTag === 'select') return;
        
        e.preventDefault();
        deleteSelectedElement();
    }
}

// ===== Pricing Calculation =====
function updatePrices() {
    const config = PRODUCT_CONFIG[currentProduct];
    const base = config.basePrice;
    
    // Add size premium
    let sizePremium = 0;
    if (currentProduct === 'TSHIRT' && (currentSize === 'XL' || currentSize === 'XXL')) {
        sizePremium = currentSize === 'XXL' ? 10 : 5;
    } else if (currentProduct === 'MUG' && currentSize === 'Large') {
        sizePremium = 5;
    } else if (currentProduct === 'MEDAL' && currentSize === 'Large') {
        sizePremium = 10;
    } else if (currentProduct === 'BAG' && currentSize === 'Large') {
        sizePremium = 5;
    }

    const hasCustomizations = elements.length > 0;
    const designFee = hasCustomizations ? 10 : 0;
    
    const unitPrice = base + sizePremium + designFee;
    const totalPrice = unitPrice * quantity;

    // Show/hide design fee row
    const designRow = document.getElementById('price-design-row');
    if (hasCustomizations) {
        designRow.classList.remove('hidden');
    } else {
        designRow.classList.add('hidden');
    }

    document.getElementById('price-base').textContent = `${base.toFixed(2)} ر.س`;
    document.getElementById('price-size-premium').textContent = `+${sizePremium.toFixed(2)} ر.س`;
    document.getElementById('price-unit').textContent = `${unitPrice.toFixed(2)} ر.س`;
    document.getElementById('price-total').textContent = `${totalPrice.toFixed(2)} ر.س`;
    document.getElementById('price-total-details').textContent = `${unitPrice.toFixed(2)} ر.س × ${quantity} قطعة`;
}

function adjustQty(delta) {
    const inp = document.getElementById('qty-input');
    quantity = Math.max(1, Math.min(100, quantity + delta));
    inp.value = quantity;
    updatePrices();
}

function handleQtyChange(val) {
    quantity = Math.max(1, Math.min(100, parseInt(val) || 1));
    document.getElementById('qty-input').value = quantity;
    updatePrices();
}

// ===== Cylindrical Warp Transform (Mug surface wrapping) =====
function drawCylindricalWarp(srcCanvas, destCtx, printArea) {
    const pa_x = printArea.x;
    const pa_y = printArea.y;
    const pa_w = printArea.width;
    const pa_h = printArea.height;
    
    const mid_x = pa_x + pa_w / 2;
    const half_w = pa_w / 2;
    
    const phi = 50 * Math.PI / 180; // 50 degrees wrap angle
    const sin_phi = Math.sin(phi);
    const V = 6.5; // Curvature depth
    
    // Copy background/everything outside first to preserve elements
    destCtx.drawImage(srcCanvas, 0, 0);
    destCtx.clearRect(pa_x, pa_y, pa_w, pa_h);
    
    // Slice and project column by column
    for (let x = pa_x; x < pa_x + pa_w; x++) {
        const u_proj = (x - mid_x) / half_w;
        if (Math.abs(u_proj) <= 1.0) {
            const sin_val = Math.max(-0.99, Math.min(0.99, u_proj * sin_phi));
            const u_flat = Math.asin(sin_val) / phi;
            const src_x = mid_x + u_flat * half_w;
            
            // Smile curve offset
            const dy = V * Math.sqrt(1 - sin_val * sin_val);
            
            destCtx.drawImage(
                srcCanvas,
                Math.round(src_x), pa_y, 1, pa_h,
                x, pa_y + dy, 1, pa_h
            );
        }
    }
}

// ===== Canvas High-Fidelity Rendering & Blending Helper =====
function renderProductCanvas(targetCtx, targetWidth, targetHeight, showGuidelines) {
    targetCtx.clearRect(0, 0, targetWidth, targetHeight);
    
    if (showGuidelines) {
        // Draw grid background
        targetCtx.fillStyle = "#160e24";
        targetCtx.fillRect(0, 0, targetWidth, targetHeight);

        // Draw subtle grid lines
        targetCtx.strokeStyle = "rgba(255, 255, 255, 0.02)";
        targetCtx.lineWidth = 1;
        for (let i = 0; i < targetWidth; i += 25) {
            targetCtx.beginPath();
            targetCtx.moveTo(i, 0); targetCtx.lineTo(i, targetHeight);
            targetCtx.stroke();
            targetCtx.beginPath();
            targetCtx.moveTo(0, i); targetCtx.lineTo(targetWidth, i);
            targetCtx.stroke();
        }
    } else {
        // Dark theme preview container background
        targetCtx.fillStyle = '#0b0615';
        targetCtx.fillRect(0, 0, targetWidth, targetHeight);
    }
    
    // Draw the high-fidelity composited offscreen canvas
    targetCtx.drawImage(offscreenCanvas, 0, 0, targetWidth, targetHeight);
    
    if (showGuidelines) {
        // Draw Printable Area dashed bounding box
        const pa = PRODUCT_CONFIG[currentProduct].printArea;
        targetCtx.save();
        targetCtx.strokeStyle = "rgba(124, 58, 237, 0.5)";
        targetCtx.lineWidth = 1.5;
        targetCtx.setLineDash([5, 4]);
        targetCtx.strokeRect(pa.x, pa.y, pa.width, pa.height);
        targetCtx.restore();

        // Draw Printable safe-zone label
        targetCtx.fillStyle = "rgba(124, 58, 237, 0.4)";
        targetCtx.font = "10px Cairo, sans-serif";
        targetCtx.textAlign = "center";
        targetCtx.fillText("منطقة الطباعة الآمنة (Print Safe Zone)", pa.x + pa.width / 2, pa.y - 6);

        // Draw selection highlights and handles on the active element
        if (selectedElementId) {
            const el = elements.find(e => e.id === selectedElementId);
            if (el) {
                targetCtx.save();
                targetCtx.strokeStyle = '#7C3AED';
                targetCtx.lineWidth = 1.5;
                targetCtx.strokeRect(el.x - 2, el.y - 2, el.width + 4, el.height + 4);
                
                // Draw resize handles
                const corners = [
                    { x: el.x, y: el.y },
                    { x: el.x + el.width, y: el.y },
                    { x: el.x, y: el.y + el.height },
                    { x: el.x + el.width, y: el.y + el.height }
                ];
                
                targetCtx.fillStyle = '#FFFFFF';
                targetCtx.strokeStyle = '#7C3AED';
                targetCtx.lineWidth = 1;
                
                corners.forEach(pt => {
                    targetCtx.fillRect(pt.x - HANDLE_SIZE/2, pt.y - HANDLE_SIZE/2, HANDLE_SIZE, HANDLE_SIZE);
                    targetCtx.strokeRect(pt.x - HANDLE_SIZE/2, pt.y - HANDLE_SIZE/2, HANDLE_SIZE, HANDLE_SIZE);
                });
                targetCtx.restore();
            }
        }
    }
}

// ===== Canvas Drawing Loop =====
function drawLoop() {
    if (!canvas || !ctx) return;

    // 1. Clear offscreen canvas
    offscreenCtx.clearRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);

    // 2. Draw colorized body
    if (isProductImageLoaded && productImageObj) {
        offscreenCtx.save();
        offscreenCtx.drawImage(productImageObj, 0, 0, CANVAS_SIZE, CANVAS_SIZE);
        
        offscreenCtx.globalCompositeOperation = "multiply";
        offscreenCtx.fillStyle = currentColor;
        offscreenCtx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);
        
        offscreenCtx.globalCompositeOperation = "destination-in";
        offscreenCtx.drawImage(productImageObj, 0, 0, CANVAS_SIZE, CANVAS_SIZE);
        offscreenCtx.restore();
    }

    // 3. Draw flat design elements on designCanvas
    designCtx.clearRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);
    elements.forEach(el => {
        designCtx.save();
        
        const cx = el.x + el.width / 2;
        const cy = el.y + el.height / 2;

        designCtx.translate(cx, cy);
        designCtx.rotate((el.rotation * Math.PI) / 180);
        designCtx.translate(-cx, -cy);

        if (el.type === 'text') {
            designCtx.font = `${el.fontStyle} ${el.fontWeight} ${el.fontSize}px ${el.fontFamily}`;
            designCtx.fillStyle = el.fontColor;
            designCtx.textAlign = 'center';
            designCtx.textBaseline = 'middle';
            designCtx.fillText(el.text, cx, cy);
        } else if (el.type === 'image' && el.imageElement) {
            designCtx.drawImage(el.imageElement, el.x, el.y, el.width, el.height);
        }

        designCtx.restore();
    });

    // 4. Apply warp if product is MUG
    const pa = PRODUCT_CONFIG[currentProduct].printArea;
    warpedCtx.clearRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);
    if (currentProduct === 'MUG') {
        drawCylindricalWarp(designCanvas, warpedCtx, pa);
    } else {
        warpedCtx.drawImage(designCanvas, 0, 0);
    }

    // 5. Composite design layer over the colored product base
    offscreenCtx.drawImage(warpedCanvas, 0, 0);

    // 6. Blend template textures (shadows & highlights) dynamically over the design
    if (isProductImageLoaded && productImageObj) {
        // Multiply shadows
        offscreenCtx.save();
        offscreenCtx.globalCompositeOperation = "multiply";
        offscreenCtx.drawImage(productImageObj, 0, 0, CANVAS_SIZE, CANVAS_SIZE);
        offscreenCtx.restore();

        // Screen highlights
        const GLOSS_FACTORS = {
            MUG: 0.55,
            MEDAL: 0.80,
            TSHIRT: 0.12,
            BAG: 0.10
        };
        const gloss = GLOSS_FACTORS[currentProduct] || 0.1;
        offscreenCtx.save();
        offscreenCtx.globalCompositeOperation = "screen";
        offscreenCtx.globalAlpha = gloss;
        offscreenCtx.drawImage(productImageObj, 0, 0, CANVAS_SIZE, CANVAS_SIZE);
        offscreenCtx.restore();
    }

    // 7. Draw onto the main editor canvas (with guidelines)
    renderProductCanvas(ctx, CANVAS_SIZE, CANVAS_SIZE, true);

    // 8. Draw onto the preview canvas (without guidelines)
    drawPreviewCanvas();

    requestAnimationFrame(drawLoop);
}

function drawPreviewCanvas() {
    if (!previewCanvas || !previewCtx) return;
    renderProductCanvas(previewCtx, previewCanvas.width, previewCanvas.height, false);
}

// ===== AJAX Add to Cart & Backend CV Mockup Generation =====
async function addToCart() {
    const btn = document.getElementById('add-to-cart-btn');
    const spinner = document.getElementById('cart-spinner');
    const btnText = document.getElementById('cart-btn-text');

    spinner.classList.remove('hidden');
    btnText.textContent = "جاري تهيئة المعاينة الواقعية بالذكاء الاصطناعي...";
    btn.disabled = true;

    // Build design elements JSON payload
    const elementsPayload = elements.map(el => {
        const base = {
            id: el.id,
            type: el.type,
            x: el.x,
            y: el.y,
            width: el.width,
            height: el.height,
            rotation: el.rotation
        };

        if (el.type === 'image') {
            return {
                ...base,
                imageUrl: el.imageUrl,
                naturalWidth: el.naturalWidth,
                naturalHeight: el.naturalHeight
            };
        } else {
            return {
                ...base,
                text: el.text,
                fontFamily: el.fontFamily,
                fontSize: el.fontSize,
                fontColor: el.fontColor,
                fontWeight: el.fontWeight,
                fontStyle: el.fontStyle
            };
        }
    });

    try {
        // Post design canvas parameters to server to run OpenCV warping and folding shaders
        const response = await fetch(generatePreviewUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({
                productType: currentProduct,
                productColor: currentColor,
                elements: elementsPayload
            })
        });

        const result = await response.json();
        
        if (response.ok && result.success) {
            // Success: Construct CartItem
            const config = PRODUCT_CONFIG[currentProduct];
            const sizePremium = (currentProduct === 'TSHIRT' && (currentSize === 'XL' || currentSize === 'XXL')) 
                ? (currentSize === 'XXL' ? 10 : 5) 
                : ((currentProduct === 'MUG' && currentSize === 'Large') ? 5 : 0);
            
            const hasCustom = elements.length > 0;
            const designFee = hasCustom ? 10 : 0;
            const unitPrice = config.basePrice + sizePremium + designFee;

            // Collect text strings
            const customText = elements
                .filter(el => el.type === 'text')
                .map(el => el.text)
                .join(', ');

            // Collect logo paths
            const customImageUrl = elements
                .filter(el => el.type === 'image')
                .map(el => el.imageUrl)
                .join(', ');

            const cartItem = {
                id: 'cart_' + Date.now() + '_' + Math.random().toString(36).substr(2, 4),
                productType: currentProduct,
                productName: config.name,
                productNameAr: config.nameAr,
                color: currentColor,
                size: currentSize,
                quantity: quantity,
                unitPrice: unitPrice,
                designDataUrl: result.finalPreviewUrl,   // Warped photorealistic mockup
                customDesignUrl: result.customDesignUrl, // Isolated transparent print layer
                customText: customText,
                customImageUrl: customImageUrl,
                designData: {
                    productType: currentProduct,
                    baseColor: currentColor,
                    size: currentSize,
                    quantity: quantity,
                    finalPreviewUrl: result.finalPreviewUrl,
                    isolatedDesignUrl: result.customDesignUrl,
                    elements: elementsPayload
                }
            };

            // Push to local storage
            const cart = JSON.parse(localStorage.getItem('absher_cart') || '[]');
            cart.push(cartItem);
            localStorage.setItem('absher_cart', JSON.stringify(cart));

            // Success animation
            btnText.textContent = "✓ تمت الإضافة بنجاح! جاري الانتقال للسلة...";
            btn.className = "w-full py-3.5 rounded-xl bg-green-500 text-white font-bold text-xs shadow-lg shadow-green-500/20 hover:scale-[1.01] transition-all cursor-pointer flex items-center justify-center gap-2";
            
            setTimeout(() => {
                window.location.href = cartUrl;
            }, 1200);

        } else {
            throw new Error(result.error || 'فشلت معالجة الخريطة الواقعية للمنتج.');
        }
    } catch (err) {
        alert(err.message);
        spinner.classList.add('hidden');
        btnText.textContent = "إضافة إلى السلة (Add to Cart)";
        btn.disabled = false;
    }
}
