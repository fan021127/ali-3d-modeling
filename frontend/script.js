const API_BASE = window.location.origin + '/api';
let currentDesigns = [];
let selectedDesign = null;
let viewer = null;
let currentMode = 'ai';
let aiConfigured = false;
let aiPollTimer = null;

function initParticles() {
    const canvas = document.getElementById('particle-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w, h, particles = [];

    function resize() {
        w = canvas.width = window.innerWidth;
        h = canvas.height = window.innerHeight;
    }
    resize();
    window.addEventListener('resize', resize);

    for (let i = 0; i < 60; i++) {
        particles.push({
            x: Math.random() * w,
            y: Math.random() * h,
            vx: (Math.random() - 0.5) * 0.3,
            vy: (Math.random() - 0.5) * 0.3,
            r: Math.random() * 1.5 + 0.5,
            a: Math.random() * 0.3 + 0.1
        });
    }

    function draw() {
        ctx.clearRect(0, 0, w, h);
        particles.forEach(p => {
            p.x += p.vx;
            p.y += p.vy;
            if (p.x < 0) p.x = w;
            if (p.x > w) p.x = 0;
            if (p.y < 0) p.y = h;
            if (p.y > h) p.y = 0;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(0, 212, 255, ${p.a})`;
            ctx.fill();
        });

        for (let i = 0; i < particles.length; i++) {
            for (let j = i + 1; j < particles.length; j++) {
                const dx = particles[i].x - particles[j].x;
                const dy = particles[i].y - particles[j].y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < 120) {
                    ctx.beginPath();
                    ctx.moveTo(particles[i].x, particles[i].y);
                    ctx.lineTo(particles[j].x, particles[j].y);
                    ctx.strokeStyle = `rgba(0, 212, 255, ${0.06 * (1 - dist / 120)})`;
                    ctx.lineWidth = 0.5;
                    ctx.stroke();
                }
            }
        }
        requestAnimationFrame(draw);
    }
    draw();
}

function showLoading(text, showCancel) {
    const overlay = document.getElementById('loading-overlay');
    const title = document.getElementById('loading-title');
    const desc = document.getElementById('loading-text');
    const bar = document.getElementById('loading-bar-fill');
    const cancelBtn = document.getElementById('loading-cancel');
    title.textContent = 'AI 正在处理';
    desc.textContent = text;
    bar.style.width = '0%';
    bar.classList.remove('ai-progress');
    overlay.classList.add('active');
    cancelBtn.style.display = showCancel ? '' : 'none';
    let progress = 0;
    const iv = setInterval(() => {
        progress += Math.random() * 15;
        if (progress > 90) progress = 90;
        bar.style.width = progress + '%';
    }, 300);
    overlay._iv = iv;
}

function showAILoading(text) {
    const overlay = document.getElementById('loading-overlay');
    const title = document.getElementById('loading-title');
    const desc = document.getElementById('loading-text');
    const bar = document.getElementById('loading-bar-fill');
    const cancelBtn = document.getElementById('loading-cancel');
    title.textContent = 'Tripo 3D生成中';
    desc.textContent = text;
    bar.style.width = '0%';
    bar.classList.add('ai-progress');
    overlay.classList.add('active');
    cancelBtn.style.display = '';
    if (overlay._iv) clearInterval(overlay._iv);
}

function updateAILoading(progress, text) {
    const desc = document.getElementById('loading-text');
    const bar = document.getElementById('loading-bar-fill');
    bar.style.width = progress + '%';
    if (text) desc.textContent = text;
}

function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    const bar = document.getElementById('loading-bar-fill');
    if (overlay._iv) clearInterval(overlay._iv);
    bar.classList.remove('ai-progress');
    bar.style.width = '100%';
    setTimeout(() => {
        overlay.classList.remove('active');
        bar.style.width = '0%';
    }, 400);
}

function cancelAIGeneration() {
    if (aiPollTimer) {
        clearInterval(aiPollTimer);
        aiPollTimer = null;
    }
    hideLoading();
    setStatus('已取消', 'ready');
}

function setStatus(text, type) {
    const dot = document.querySelector('.status-dot');
    const txt = document.querySelector('.status-text');
    txt.textContent = text;
    if (type === 'busy') {
        dot.style.background = '#f59e0b';
        dot.style.boxShadow = '0 0 8px #f59e0b';
    } else if (type === 'done') {
        dot.style.background = '#10b981';
        dot.style.boxShadow = '0 0 8px #10b981';
    } else {
        dot.style.background = '#06ffd0';
        dot.style.boxShadow = '0 0 8px #06ffd0';
    }
}

function setBreadcrumb(step) {
    ['bc-step1', 'bc-step2', 'bc-step3'].forEach((id, i) => {
        const el = document.getElementById(id);
        el.classList.remove('active', 'completed');
        if (i + 1 < step) el.classList.add('completed');
        if (i + 1 === step) el.classList.add('active');
    });
}

function showPanel(panelId) {
    const panels = ['settings-panel', 'input-panel', 'designs-panel', 'info-panel'];
    panels.forEach(id => {
        document.getElementById(id).style.display = id === panelId ? '' : 'none';
    });

    if (panelId === 'input-panel') {
        setBreadcrumb(1);
        document.getElementById('canvas-back-bar').style.display = 'none';
    } else if (panelId === 'designs-panel') {
        setBreadcrumb(2);
        document.getElementById('canvas-back-bar').style.display = 'none';
    } else if (panelId === 'info-panel') {
        setBreadcrumb(3);
        document.getElementById('canvas-back-bar').style.display = '';
    }
}

async function checkAIStatus() {
    try {
        const resp = await fetch(`${API_BASE}/ai/status`);
        const data = await resp.json();
        aiConfigured = data.configured;
        updateAIStatusUI();
    } catch (e) {}
}

function updateAIStatusUI() {
    const chip = document.getElementById('ai-status-chip');
    const text = document.getElementById('ai-status-text');
    const keyStatus = document.getElementById('ai-key-status');
    const modeAi = document.getElementById('mode-ai');

    if (aiConfigured) {
        chip.classList.add('active');
        text.textContent = '百炼AI已就绪';
        if (keyStatus) keyStatus.style.display = '';
    } else {
        chip.classList.remove('active');
        text.textContent = '百炼AI未配置';
        if (keyStatus) keyStatus.style.display = 'none';
    }
}

async function saveAPIKey() {
    const input = document.getElementById('api-key-input');
    const key = input.value.trim();
    if (!key) { input.focus(); return; }

    try {
        const resp = await fetch(`${API_BASE}/ai/config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ api_key: key })
        });
        const data = await resp.json();
        if (data.success) {
            aiConfigured = true;
            updateAIStatusUI();
            input.value = '';
            showPanel('input-panel');
        }
    } catch (e) {
        console.error(e);
    }
}

async function analyzeIdea() {
    const input = document.getElementById('idea-input').value.trim();
    if (!input) {
        document.getElementById('idea-input').focus();
        return;
    }

    if (currentMode === 'ai') {
        if (!aiConfigured) {
            showPanel('settings-panel');
            return;
        }
        await startAIGeneration(input);
    } else {
        await startQuickGeneration(input);
    }
}

async function startAIGeneration(prompt) {
    const model = document.getElementById('ai-model-choice')?.value || 'Tripo/Tripo-P1.0';
    showAILoading('正在提交到阿里云 Tripo 3D生成...');
    setStatus('AI生成中...', 'busy');

    try {
        const resp = await fetch(`${API_BASE}/ai/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt, model })
        });
        const data = await resp.json();

        if (!data.success) {
            hideLoading();
            setStatus('生成失败', 'error');
            return;
        }

        const taskId = data.task_id;
        startAIProgressPoll(taskId);

    } catch (err) {
        hideLoading();
        setStatus('请求失败', 'error');
        console.error(err);
    }
}

function startAIProgressPoll(taskId) {
    if (aiPollTimer) clearInterval(aiPollTimer);

    let elapsed = 0;
    aiPollTimer = setInterval(async () => {
        elapsed += 5;
        try {
            const resp = await fetch(`${API_BASE}/ai/progress/${taskId}`);
            const data = await resp.json();

            if (!data.success) {
                clearInterval(aiPollTimer);
                aiPollTimer = null;
                hideLoading();
                setStatus('查询失败', 'error');
                return;
            }

            const status = data.status;
            const progress = data.progress || 0;

            const statusTexts = {
                'PENDING': '排队等待中...',
                'RUNNING': 'Tripo 正在建模...',
                'SUCCEEDED': '生成完成！',
                'FAILED': '生成失败',
                'CANCELED': '已取消'
            };

            updateAILoading(progress, statusTexts[status] || `状态: ${status} (${elapsed}s)`);

            if (status === 'SUCCEEDED') {
                clearInterval(aiPollTimer);
                aiPollTimer = null;
                hideLoading();

                selectedDesign = {
                    mode: 'ai',
                    model: 'ai_generated',
                    name: 'AI 生成模型',
                    style: 'realistic',
                    shape: 'AI',
                    task_id: taskId,
                    model_urls: data.model_urls || {},
                    thumbnail_url: data.thumbnail_url || '',
                    texture_urls: data.texture_urls || []
                };

                showAIModelResult(selectedDesign);
                setBreadcrumb(3);
                setStatus('模型就绪', 'done');

            } else if (status === 'FAILED' || status === 'CANCELED') {
                clearInterval(aiPollTimer);
                aiPollTimer = null;
                hideLoading();
                setStatus(status === 'FAILED' ? '生成失败' : '已取消', 'error');
            }
        } catch (err) {
            console.error(err);
        }
    }, 5000);
}

function showAIModelResult(design) {
    document.getElementById('canvas-empty').style.display = 'none';
    document.getElementById('bottom-bar').style.display = '';

    showPanel('info-panel');

    document.getElementById('vertex-count').textContent = 'AI';
    document.getElementById('face-count').textContent = 'AI';
    document.getElementById('design-style').textContent = 'Tripo';
    document.getElementById('design-type').textContent = '阿里云Tripo生成';

    const aiSection = document.getElementById('ai-model-section');
    const localSection = document.getElementById('local-model-section');
    aiSection.style.display = '';
    localSection.style.display = 'none';

    if (design.thumbnail_url) {
        document.getElementById('ai-thumbnail').src = design.thumbnail_url;
    }

    const modelUrls = design.model_urls || {};
    const glbUrl = modelUrls.glb || modelUrls.gltf || '';

    if (glbUrl) {
        loadGLBFromURL(glbUrl);
    }

    document.getElementById('download-glb-btn').onclick = () => downloadAIModel('glb');
    const objBtn = document.getElementById('download-obj-btn');
    if (objBtn) objBtn.style.display = 'none';
}

async function loadGLBFromURL(url) {
    if (!viewer) {
        viewer = new ThreeViewer('threejs-container');
    }

    try {
        const loader = new THREE.GLTFLoader();
        loader.load(url, (gltf) => {
            viewer.clearScene();
            const model = gltf.scene;

            model.traverse((child) => {
                if (child.isMesh) {
                    if (!child.material || child.material.type === 'MeshBasicMaterial') {
                        child.material = new THREE.MeshPhysicalMaterial({
                            color: new THREE.Color('#00d4ff'),
                            metalness: 0.15,
                            roughness: 0.35,
                            clearcoat: 0.4,
                            clearcoatRoughness: 0.2,
                            reflectivity: 0.5
                        });
                    } else {
                        child.material.metalness = 0.15;
                        child.material.roughness = 0.35;
                        child.material.clearcoat = 0.4;
                        child.material.clearcoatRoughness = 0.2;
                    }
                    child.castShadow = true;
                    child.receiveShadow = true;
                }
            });

            viewer.scene.add(model);
            viewer._autoFrame(model);
        }, undefined, (err) => {
            console.error('GLB load error:', err);
        });
    } catch (e) {
        console.error(e);
    }
}

async function downloadAIModel(format) {
    if (!selectedDesign || !selectedDesign.task_id) return;
    try {
        window.open(`${API_BASE}/ai/download/${selectedDesign.task_id}?format=${format}`, '_blank');
    } catch (e) {
        console.error(e);
    }
}

async function startQuickGeneration(input) {
    showLoading('正在解析创意构思...');
    setStatus('分析中...', 'busy');

    try {
        const resp = await fetch(`${API_BASE}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ idea: input })
        });
        const data = await resp.json();
        hideLoading();

        if (data.success) {
            currentDesigns = data.designs;
            renderDesigns(data);
            showPanel('designs-panel');
            setStatus('方案就绪', 'done');
        }
    } catch (err) {
        hideLoading();
        setStatus('连接失败', 'error');
        console.error(err);
    }
}

function renderDesigns(data) {
    const list = document.getElementById('designs-list');
    list.innerHTML = '';
    data.designs.forEach((d, i) => {
        const card = document.createElement('div');
        card.className = 'design-card fade-in-up';
        card.style.animationDelay = `${i * 0.08}s`;
        card.innerHTML = `
            <div class="dc-name">${d.name}</div>
            <div class="dc-desc">${d.description}</div>
            <span class="dc-badge">${d.shape} · ${d.style}</span>
        `;
        card.addEventListener('click', () => selectDesign(d, card));
        list.appendChild(card);
    });
}

async function selectDesign(design, cardEl) {
    document.querySelectorAll('.design-card').forEach(c => c.classList.remove('selected'));
    if (cardEl) cardEl.classList.add('selected');

    selectedDesign = design;
    showLoading('正在生成3D模型...');
    setStatus('生成模型...', 'busy');

    try {
        const resp = await fetch(`${API_BASE}/generate-model`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ design })
        });
        const data = await resp.json();
        hideLoading();

        if (data.success) {
            loadModel(data.model);
            showModelInfo(design, data.model);
            document.getElementById('canvas-empty').style.display = 'none';
            document.getElementById('bottom-bar').style.display = '';
            showPanel('info-panel');
            setStatus('模型就绪', 'done');
        }
    } catch (err) {
        hideLoading();
        setStatus('生成失败', 'error');
        console.error(err);
    }
}

function showModelInfo(design, model) {
    document.getElementById('vertex-count').textContent = model.vertex_count.toLocaleString();
    document.getElementById('face-count').textContent = model.face_count.toLocaleString();
    document.getElementById('design-style').textContent = design.style || '--';
    document.getElementById('design-type').textContent = design.shape || '--';

    document.getElementById('ai-model-section').style.display = 'none';
    document.getElementById('local-model-section').style.display = '';
}

function loadModel(modelData) {
    if (!viewer) {
        viewer = new ThreeViewer('threejs-container');
    }
    viewer.clearScene();
    viewer.loadModel(modelData.vertices, modelData.faces, modelData.normals);
}

async function regenerateModel() {
    if (!selectedDesign) return;
    const btn = document.getElementById('regenerate-btn');
    btn.disabled = true;
    showLoading('重新生成模型...');
    setStatus('重新生成...', 'busy');

    try {
        const resp = await fetch(`${API_BASE}/generate-model`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ design: selectedDesign })
        });
        const data = await resp.json();
        hideLoading();
        btn.disabled = false;

        if (data.success) {
            loadModel(data.model);
            showModelInfo(selectedDesign, data.model);
            setStatus('模型就绪', 'done');
        }
    } catch (err) {
        hideLoading();
        btn.disabled = false;
        setStatus('生成失败', 'error');
        console.error(err);
    }
}

async function exportObj() {
    if (!selectedDesign) return;
    showLoading('正在导出OBJ文件...');
    try {
        const resp = await fetch(`${API_BASE}/export-obj`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ design: selectedDesign })
        });
        const text = await resp.text();
        hideLoading();

        const blob = new Blob([text], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${selectedDesign.name || 'model'}.obj`;
        a.click();
        URL.revokeObjectURL(url);
        setStatus('导出完成', 'done');
    } catch (err) {
        hideLoading();
        setStatus('导出失败', 'error');
        console.error(err);
    }
}

function resetToInput() {
    showPanel('input-panel');
    document.getElementById('canvas-empty').style.display = '';
    document.getElementById('bottom-bar').style.display = 'none';
    document.getElementById('canvas-back-bar').style.display = 'none';
    if (viewer) viewer.clearScene();
    selectedDesign = null;
    setStatus('就绪', 'ready');
    setBreadcrumb(1);
}

function initControls() {
    document.getElementById('rotation-speed').addEventListener('input', (e) => {
        if (viewer) viewer.setRotationSpeed(e.target.value / 100 * 2);
    });

    document.getElementById('wireframe-toggle').addEventListener('change', (e) => {
        if (viewer) viewer.setWireframe(e.target.checked);
    });

    document.getElementById('light-intensity').addEventListener('input', (e) => {
        if (viewer) viewer.setLightIntensity(e.target.value / 100);
    });

    document.querySelectorAll('.color-dot').forEach(dot => {
        dot.addEventListener('click', () => {
            document.querySelectorAll('.color-dot').forEach(d => d.classList.remove('active'));
            dot.classList.add('active');
            if (viewer) viewer.setColor(dot.dataset.color);
        });
    });

    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentMode = btn.dataset.mode;
            const modeSwitch = document.querySelector('.mode-switch');
            modeSwitch.dataset.mode = currentMode;
            const inputPanel = document.getElementById('input-panel');
            inputPanel.classList.remove('mode-ai', 'mode-quick');
            inputPanel.classList.add('mode-' + currentMode);
        });
    });

    document.getElementById('toggle-key-vis').addEventListener('click', () => {
        const input = document.getElementById('api-key-input');
        const icon = document.querySelector('#toggle-key-vis i');
        if (input.type === 'password') {
            input.type = 'text';
            icon.className = 'fas fa-eye-slash';
        } else {
            input.type = 'password';
            icon.className = 'fas fa-eye';
        }
    });

    document.getElementById('save-api-key').addEventListener('click', saveAPIKey);

    document.getElementById('loading-cancel').addEventListener('click', cancelAIGeneration);

    document.getElementById('back-to-designs').addEventListener('click', () => {
        showPanel('designs-panel');
    });

    document.getElementById('back-to-input').addEventListener('click', resetToInput);
}

document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    initControls();
    checkAIStatus();

    document.getElementById('analyze-btn').addEventListener('click', analyzeIdea);

    document.getElementById('idea-input').addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            analyzeIdea();
        }
    });

    document.querySelectorAll('.glow-tag').forEach(tag => {
        tag.addEventListener('click', () => {
            document.getElementById('idea-input').value = tag.dataset.text;
        });
    });

    document.getElementById('regenerate-btn').addEventListener('click', regenerateModel);
    document.getElementById('export-obj-btn').addEventListener('click', exportObj);

    document.getElementById('toggle-sidebar').addEventListener('click', () => {
        document.getElementById('sidebar').classList.toggle('collapsed');
    });
});
