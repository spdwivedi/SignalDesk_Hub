// Main Three.js Application Controller & 4-Module HUD Orchestrator
document.addEventListener("DOMContentLoaded", () => {
    const container = document.getElementById("canvas-container") || document.body;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0c10);
    scene.fog = new THREE.FogExp2(0x0a0c10, 0.02);
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(0, 8, 18);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);
    let controls = null;
    if (typeof THREE.OrbitControls === "function") {
        controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
    }
    let scenery = null;
    if (typeof window.createScenery === "function") {
        scenery = window.createScenery("river", scene);
    }
    let bouquet = null;
    function updateBadges() {
        const ids = ["petalCount", "bloomFactor", "roseCount", "bouquetSpread", "animSpeed", "thornDensity", "stemCurve"];
        ids.forEach(id => {
            const input = document.getElementById(id);
            const valBadge = document.getElementById("val-" + id);
            if (input && valBadge) valBadge.textContent = input.value;
        });
        const roseCountEl = document.getElementById("roseCount");
        const petalCountEl = document.getElementById("petalCount");
        const rCount = parseInt(roseCountEl?.value || "3", 10);
        const pCount = parseInt(petalCountEl?.value || "36", 10);
        const rBadge = document.getElementById("roseCountBadge") || document.querySelector(".badge-rose-count");
        if (rBadge) rBadge.textContent = rCount.toString();
        const vBadge = document.getElementById("vertCountBadge") || document.querySelector(".badge-vert-count");
        if (vBadge) vBadge.textContent = (rCount * (pCount * 42 + 210)).toLocaleString();
    }
    function refreshBouquet() {
        updateBadges();
        if (bouquet && scene.remove) scene.remove(bouquet);
        const petalCount = parseInt(document.getElementById("petalCount")?.value || "36", 10);
        const bloomFactor = parseFloat(document.getElementById("bloomFactor")?.value || "0.8");
        const roseCount = parseInt(document.getElementById("roseCount")?.value || "3", 10);
        const bouquetSpread = parseFloat(document.getElementById("bouquetSpread")?.value || "2.0");
        const roseColor = document.getElementById("roseColor")?.value || "#e11d48";
        const thornDensity = parseFloat(document.getElementById("thornDensity")?.value || "0.5");
        const stemCurve = parseFloat(document.getElementById("stemCurve")?.value || "0.2");
        const params = {
            petalCount: petalCount,
            petals: petalCount,
            bloomFactor: bloomFactor,
            bloom: bloomFactor,
            openness: bloomFactor,
            roseCount: roseCount,
            count: roseCount,
            bouquetSpread: bouquetSpread,
            spread: bouquetSpread,
            roseColor: roseColor,
            color: roseColor,
            thornDensity: thornDensity,
            thorn_density: thornDensity,
            stemCurve: stemCurve,
            stem_curve: stemCurve
        };
        if (typeof window.buildBouquetGroup === "function") {
            bouquet = window.buildBouquetGroup(params);
            if (bouquet) scene.add(bouquet);
        } else if (typeof window.buildRoseMesh === "function") {
            bouquet = window.buildRoseMesh(params);
            if (bouquet) scene.add(bouquet);
        }
    }
    refreshBouquet();
    function switchScene(scType) {
        if (scenery && scene.remove) scene.remove(scenery);
        if (typeof window.createScenery === "function") {
            scenery = window.createScenery(scType || "river", scene);
        }
    }
    function switchLighting(mode) {
        const ambient = scene.children.find(c => c.isAmbientLight);
        const dirLight = scene.children.find(c => c.isDirectionalLight);
        if (mode === "dramatic" || mode === "studio") {
            if (ambient) ambient.intensity = 0.25;
            if (dirLight) { dirLight.intensity = 2.4; dirLight.color.setHex(0xffffff); }
        } else if (mode === "sunset" || mode === "golden") {
            if (ambient) ambient.intensity = 0.5;
            if (dirLight) { dirLight.intensity = 1.8; dirLight.color.setHex(0xffa255); }
        } else if (mode === "moonlight" || mode === "night") {
            if (ambient) ambient.intensity = 0.15;
            if (dirLight) { dirLight.intensity = 1.2; dirLight.color.setHex(0x99bbff); }
        } else {
            if (ambient) ambient.intensity = 0.6;
            if (dirLight) { dirLight.intensity = 1.4; dirLight.color.setHex(0xffffff); }
        }
    }
    const toggleBtn = document.getElementById("toggleHudBtn") || document.getElementById("btn-toggle-hud");
    const hudPanel = document.getElementById("studioHud") || document.getElementById("hud-container");
    if (toggleBtn && hudPanel) {
        toggleBtn.addEventListener("click", () => {
            hudPanel.style.display = (hudPanel.style.display === "none") ? "block" : "none";
        });
    }
    ["petalCount", "bloomFactor", "roseCount", "bouquetSpread", "roseColor", "stemCurve", "thornDensity", "slider-speed", "slider-bloom", "animSpeed"].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.addEventListener("input", refreshBouquet);
    });
    const sceneSelect = document.getElementById("sceneType");
    if (sceneSelect) sceneSelect.addEventListener("change", (e) => { switchScene(e.target.value); });
    const lightingSelect = document.getElementById("lightingMode");
    if (lightingSelect) lightingSelect.addEventListener("change", (e) => { switchLighting(e.target.value); });
    const modeSelect = document.getElementById("arrangementMode");
    if (modeSelect) modeSelect.addEventListener("change", refreshBouquet);
    const modeConfigs = { "btn-single": { count: 1, mode: "single" }, "btn-bouquet": { count: 7, mode: "bouquet" }, "btn-pot": { count: 3, mode: "pot" }, "btn-garden": { count: 15, mode: "garden" } };
    Object.keys(modeConfigs).forEach(btnId => {
        const el = document.getElementById(btnId);
        if (el) {
            el.addEventListener("click", () => {
                const rEl = document.getElementById("roseCount");
                if (rEl) rEl.value = modeConfigs[btnId].count;
                const mEl = document.getElementById("arrangementMode");
                if (mEl) mEl.value = modeConfigs[btnId].mode;
                refreshBouquet();
            });
        }
    });
    const resetCamBtn = document.getElementById("resetCamera");
    if (resetCamBtn) {
        resetCamBtn.addEventListener("click", () => {
            camera.position.set(0, 8, 18);
            if (controls) controls.target.set(0, 0, 0);
        });
    }
    const toggleBloomBtn = document.getElementById("toggleBloomAnim");
    if (toggleBloomBtn) {
        toggleBloomBtn.addEventListener("click", () => {
            const ar = document.getElementById("autoRotate");
            if (ar) ar.checked = !ar.checked;
            refreshBouquet();
        });
    }
    const saveBtn = document.getElementById("savePresetBtn") || document.getElementById("btn-save-preset");
    if (saveBtn) {
        saveBtn.addEventListener("click", async () => {
            const name = document.getElementById("presetName")?.value || "My Preset";
            const payload = {
                name: name,
                mode: document.getElementById("arrangementMode")?.value || "garden",
                bloom: parseFloat(document.getElementById("bloomFactor")?.value || "0.8"),
                color: document.getElementById("roseColor")?.value || "#e11d48",
                petals: parseInt(document.getElementById("petalCount")?.value || "36", 10)
            };
            try {
                await fetch("/api/presets", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });
                loadPresets();
            } catch (e) {}
        });
    }
    async function loadPresets() {
        try {
            const res = await fetch("/api/presets");
            if (res.ok) {
                const list = await res.json();
                const container = document.getElementById("presetList") || document.getElementById("presets-container");
                if (container) {
                    container.innerHTML = "";
                    list.forEach(p => {
                        const item = document.createElement("div");
                        item.className = "preset-item";
                        item.textContent = p.name || `Preset ${p.id}`;
                        container.appendChild(item);
                    });
                }
            }
        } catch (e) {}
    }
    loadPresets();
    let lastTime = performance.now();
    let frameCount = 0;
    function animate() {
        requestAnimationFrame(animate);
        const now = performance.now();
        frameCount++;
        if (now - lastTime >= 1000) {
            const fpsEl = document.getElementById("fpsCounter") || document.getElementById("tele-fps");
            if (fpsEl) fpsEl.textContent = frameCount.toString();
            frameCount = 0;
            lastTime = now;
        }
        const autoRotate = document.getElementById("autoRotate");
        const speed = parseFloat(document.getElementById("animSpeed")?.value || "1.0");
        if (autoRotate && autoRotate.checked && bouquet) {
            bouquet.rotation.y += 0.005 * speed;
        }
        if (scenery && typeof window.updateScenery === "function") {
            window.updateScenery(scenery, 0.016, speed);
        }
        if (controls) controls.update();
        renderer.render(scene, camera);
    }
    animate();
    window.addEventListener("resize", () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
});


// --- Stage 11.8: Interactive Controls & Badge Reactivity Controller ---
(function() {
    if (window.__stage11_8_reactivity_wired) return;
    window.__stage11_8_reactivity_wired = true;
    function syncBadgesAndReactivity() {
        const ids = ['petalCount', 'bloomFactor', 'roseCount', 'bouquetSpread', 'animSpeed', 'thornDensity', 'stemCurve'];
        ids.forEach(id => {
            const input = document.getElementById(id);
            const valBadge = document.getElementById('val-' + id);
            if (input && valBadge) valBadge.textContent = input.value;
        });
        const rEl = document.getElementById('roseCount');
        const pEl = document.getElementById('petalCount');
        const rCount = parseInt(rEl?.value || '3', 10);
        const pCount = parseInt(pEl?.value || '36', 10);
        const rBadge = document.getElementById('roseCountBadge') || document.querySelector('.badge-rose-count');
        if (rBadge) rBadge.textContent = rCount.toString();
        const vBadge = document.getElementById('vertCountBadge') || document.querySelector('.badge-vert-count');
        if (vBadge) vBadge.textContent = (rCount * (pCount * 42 + 210)).toLocaleString();
    }
    function bindEvents() {
        const trigger = () => {
            syncBadgesAndReactivity();
            if (typeof refreshBouquet === 'function') refreshBouquet();
            else if (typeof window.refreshBouquet === 'function') window.refreshBouquet();
        };
        ['petalCount', 'bloomFactor', 'roseCount', 'bouquetSpread', 'roseColor', 'stemCurve', 'thornDensity', 'slider-speed', 'slider-bloom', 'animSpeed'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.addEventListener('input', trigger);
        });
        const modeConfigs = { 'btn-single': { count: 1, mode: 'single' }, 'btn-bouquet': { count: 7, mode: 'bouquet' }, 'btn-pot': { count: 3, mode: 'pot' }, 'btn-garden': { count: 15, mode: 'garden' } };
        Object.keys(modeConfigs).forEach(btnId => {
            const el = document.getElementById(btnId);
            if (el) {
                el.addEventListener('click', () => {
                    const rEl = document.getElementById('roseCount');
                    if (rEl) rEl.value = modeConfigs[btnId].count;
                    const mEl = document.getElementById('arrangementMode');
                    if (mEl) mEl.value = modeConfigs[btnId].mode;
                    trigger();
                });
            }
        });
        const sceneSelect = document.getElementById('sceneType');
        if (sceneSelect) sceneSelect.addEventListener('change', (e) => {
            if (typeof switchScene === 'function') switchScene(e.target.value);
            else trigger();
        });
        const lightSelect = document.getElementById('lightingMode');
        if (lightSelect) lightSelect.addEventListener('change', (e) => {
            if (typeof switchLighting === 'function') switchLighting(e.target.value);
            else trigger();
        });
        syncBadgesAndReactivity();
    }
    if (document.readyState === 'loading') {
        window.addEventListener('DOMContentLoaded', bindEvents);
    } else {
        bindEvents();
    }
})();
