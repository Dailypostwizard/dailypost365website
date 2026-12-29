/* =====================================================================
   DAILYPOST365 V112.0 — SHARED CLIENT RUNTIME (CACHED IMMUTABLY ON EDGE)
   Search (Ctrl+K), Single-Player YouTube Facade, USD/AED Crypto Backoff,
   Local Timezone Kickoffs, Tab Controllers & 3D Oil & Gas Process Plant
   ===================================================================== */

function openLegalDisclaimer() {
    var m = document.getElementById('legal-disclaimer-modal');
    if (m) m.classList.add('open');
}
function closeLegalDisclaimer() {
    var m = document.getElementById('legal-disclaimer-modal');
    if (m) m.classList.remove('open');
}
function toggleMobileDrawer() {
    var d = document.getElementById('mobile-drawer');
    if (d) d.classList.toggle('open');
}
function toggleTickerPause() {
    var bar = document.getElementById('ct-bar');
    var btn = document.getElementById('ct-pause-btn');
    if (!bar) return;
    var paused = bar.classList.toggle('ct-paused');
    if (btn) btn.innerHTML = paused ? '<i class="fas fa-play"></i>' : '<i class="fas fa-pause"></i>';
}

function applyZenithTheme(mode) {
    var html = document.documentElement;
    var lbl = document.getElementById('theme-switch-label');
    if (mode === 'gold') {
        html.classList.add('zenith-gold');
        if (lbl) lbl.textContent = 'Gold';
    } else {
        html.classList.remove('zenith-gold');
        if (lbl) lbl.textContent = 'Cyber';
    }
}
function toggleZenithTheme() {
    var next = document.documentElement.classList.contains('zenith-gold') ? 'cyber' : 'gold';
    applyZenithTheme(next);
    try { localStorage.setItem('dp365_zenith_theme', next); } catch (e) {}
}
(function () {
    try {
        var saved = localStorage.getItem('dp365_zenith_theme');
        if (saved) applyZenithTheme(saved);
    } catch (e) {}
})();

// Single-Active-Player Lite YouTube Facade (zero overlapping audio)
var activeYtEl = null;
var activeYtSnapshot = '';
function loadYtEmbed(el) {
    if (!el || el.dataset.loaded === '1') return;
    if (activeYtEl && activeYtEl !== el && activeYtSnapshot) {
        activeYtEl.innerHTML = activeYtSnapshot;
        activeYtEl.dataset.loaded = '0';
        activeYtEl.style.cursor = 'pointer';
    }
    activeYtEl = el;
    activeYtSnapshot = el.innerHTML;
    el.dataset.loaded = '1';
    var vid = el.getAttribute('data-yt-id');
    var title = el.getAttribute('data-yt-title') || 'DailyPost365 Video';
    var iframe = document.createElement('iframe');
    iframe.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(vid) + '?autoplay=1&rel=0';
    iframe.title = title;
    iframe.style.cssText = 'position:absolute; inset:0; width:100%; height:100%; border:none;';
    iframe.setAttribute('allow', 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share');
    iframe.setAttribute('allowfullscreen', '');
    el.innerHTML = '';
    el.appendChild(iframe);
    el.style.cursor = 'default';
}

function shareVideo(vid, title) {
    var url = 'https://www.youtube.com/watch?v=' + encodeURIComponent(vid);
    if (navigator.share) {
        navigator.share({ title: title + ' | DailyPost365', url: url }).catch(function () {});
    } else if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function () {
            alert('Video link copied: ' + url);
        }).catch(function () { window.open('https://wa.me/?text=' + encodeURIComponent(title + ' ' + url), '_blank'); });
    } else {
        window.open('https://wa.me/?text=' + encodeURIComponent(title + ' ' + url), '_blank');
    }
}

// Scoreboard Tab & Filter Controllers
function switchCrTab(tab, btn) {
    document.querySelectorAll('.cr-tab-btn').forEach(function (b) { b.classList.remove('active'); b.setAttribute('aria-selected', 'false'); });
    if (btn) { btn.classList.add('active'); btn.setAttribute('aria-selected', 'true'); }
    ['live', 'results', 'fixtures', 'tables', 'news'].forEach(function (t) {
        var el = document.getElementById('cr-' + t + '-tab');
        if (!el) return;
        var isGrid = (t === 'live' || t === 'results' || t === 'fixtures');
        el.style.display = (t === tab) ? (isGrid ? 'grid' : 'block') : 'none';
    });
}
function switchCrRankings(fmt, btn) {
    btn.parentElement.querySelectorAll('.sub-pill-btn').forEach(function (b) { b.classList.remove('active'); });
    btn.classList.add('active');
    document.querySelectorAll('.cr-rank-panel').forEach(function (p) {
        p.style.display = (p.id === 'cr-rk-' + fmt) ? 'block' : 'none';
    });
}
function switchFbTab(tab, btn) {
    document.querySelectorAll('.fb-tab-btn').forEach(function (b) { b.classList.remove('active'); b.setAttribute('aria-selected', 'false'); });
    if (btn) { btn.classList.add('active'); btn.setAttribute('aria-selected', 'true'); }
    var flt = document.getElementById('fb-league-filters');
    if (flt) flt.style.display = (tab === 'live' || tab === 'fixtures') ? 'flex' : 'none';
    ['live', 'fixtures', 'tables', 'news'].forEach(function (t) {
        var el = document.getElementById('fb-' + t + '-tab');
        if (!el) return;
        var isGrid = (t === 'live' || t === 'fixtures');
        el.style.display = (t === tab) ? (isGrid ? 'grid' : 'block') : 'none';
    });
}
function filterFbLeague(code, btn) {
    document.querySelectorAll('#fb-league-filters .sub-pill-btn').forEach(function (b) { b.classList.remove('active'); });
    if (btn) btn.classList.add('active');
    document.querySelectorAll('#fb-live-tab .sb-match-card, #fb-fixtures-tab .sb-match-card').forEach(function (card) {
        var lg = card.getAttribute('data-league');
        card.style.display = (code === 'ALL' || lg === code) ? '' : 'none';
    });
}
function switchFbStandings(code, btn) {
    btn.parentElement.querySelectorAll('.sub-pill-btn').forEach(function (b) { b.classList.remove('active'); });
    btn.classList.add('active');
    document.querySelectorAll('.fb-standings-panel').forEach(function (p) {
        p.style.display = (p.id === 'fb-st-' + code) ? 'block' : 'none';
    });
}

// Instant On-Site Search Modal (loads /data/search_index.json once on demand)
var cachedSearchItems = null;
function openSearchModal(prefill) {
    var m = document.getElementById('search-modal');
    var inp = document.getElementById('dp-search-input');
    if (!m || !inp) return;
    m.classList.add('open');
    if (typeof prefill === 'string') inp.value = prefill;
    if (cachedSearchItems) {
        renderSearchResults(inp.value);
    } else {
        fetch('/data/search_index.json')
            .then(function (r) { return r.json(); })
            .then(function (d) { cachedSearchItems = Array.isArray(d.items) ? d.items : []; renderSearchResults(inp.value); })
            .catch(function () { cachedSearchItems = []; renderSearchResults(inp.value); });
    }
    setTimeout(function () { inp.focus(); }, 40);
}
function closeSearchModal() {
    var m = document.getElementById('search-modal');
    if (m) m.classList.remove('open');
}
function renderSearchResults(q) {
    var box = document.getElementById('dp-search-results');
    if (!box) return;
    var items = cachedSearchItems || [];
    var query = (q || '').trim().toLowerCase();
    var matches = query
        ? items.filter(function (it) { return (it.title + ' ' + it.category + ' ' + (it.tags || '')).toLowerCase().indexOf(query) !== -1; }).slice(0, 14)
        : items.slice(0, 10);
    if (!matches.length) {
        box.innerHTML = '<div style="padding:20px; color:#94a3b8; font-size:0.86rem;">No matches found. Try Cricket, Football, FPSO, FLNG, 3D Plant, Crypto, Studios, or Cricket Strategy App.</div>';
        return;
    }
    box.innerHTML = matches.map(function (it) {
        return '<a class="search-result-row" href="' + it.href + '" onclick="closeSearchModal()">' +
            '<div><div style="font-weight:700; font-size:0.86rem;">' + it.title.replace(/</g, '&lt;') + '</div>' +
            '<div style="font-size:0.72rem; color:#94a3b8;">' + it.category.replace(/</g, '&lt;') + '</div></div>' +
            '<span style="font-size:0.7rem; color:#39ff14; font-weight:800; text-transform:uppercase;">Open &rarr;</span></a>';
    }).join('');
}
document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openSearchModal(); }
    if (e.key === 'Escape') { closeSearchModal(); closeLegalDisclaimer(); }
});

// Crypto USD / AED Toggle + Safe Rate-Limit Backoff Polling
var currentCurrency = 'USD';
var latestCrypto = window.__DP365_CRYPTO_SEED__ || {};
var USD_AED = 3.6725;
function renderCryptoUI() {
    var btn = document.getElementById('curr-toggle-btn');
    if (btn) btn.textContent = currentCurrency === 'USD' ? 'USD → AED' : 'AED → USD';
    ['btc', 'eth', 'sol', 'sui', 'bnb'].forEach(function (k) {
        var item = latestCrypto[k];
        if (!item) return;
        var val = currentCurrency === 'AED'
            ? 'AED ' + (item.usd * USD_AED).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
            : '$' + item.usd.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        var el = document.getElementById('val-' + k);
        if (el) el.textContent = val;
        var chgEl = document.getElementById('chg-' + k);
        if (chgEl && typeof item.change_24h === 'number') {
            chgEl.textContent = (item.change_24h >= 0 ? '+' : '') + item.change_24h.toFixed(2) + '%';
            chgEl.className = 'chg-pill ' + (item.change_24h >= 0 ? 'chg-up' : 'chg-dn');
        }
    });
}
function toggleCurrency() {
    currentCurrency = (currentCurrency === 'USD') ? 'AED' : 'USD';
    renderCryptoUI();
}

// 3D Oil & Gas Process Plant Controller
var plantControlAPI = { setView: function () {}, toggleSpin: function () {} };
function setPlantView(key, btn) {
    document.querySelectorAll('.plant-hud-controls .plant-preset-btn').forEach(function (b) { b.classList.remove('active'); });
    if (btn) btn.classList.add('active');
    plantControlAPI.setView(key);
}
function togglePlantSpin() { plantControlAPI.toggleSpin(); }

window.addEventListener('DOMContentLoaded', function () {
    var sInp = document.getElementById('dp-search-input');
    if (sInp) sInp.addEventListener('input', function () { renderSearchResults(sInp.value); });
    var params = new URLSearchParams(window.location.search);
    if (params.get('q')) openSearchModal(params.get('q'));

    // Convert ISO UTC match kickoffs & verification timestamps to visitor's local timezone
    document.querySelectorAll('time.local-kickoff[datetime]').forEach(function (tEl) {
        var d = new Date(tEl.getAttribute('datetime'));
        if (!isNaN(d.getTime())) {
            tEl.textContent = d.toLocaleString(undefined, { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
        }
    });
    document.querySelectorAll('time.local-build-time[datetime]').forEach(function (tEl) {
        var d = new Date(tEl.getAttribute('datetime'));
        if (!isNaN(d.getTime())) {
            tEl.textContent = d.toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
        }
    });

    // Live Crypto Sync (60s cadence with backoff)
    var cryptoBackoff = 60000;
    async function syncPrices() {
        if (document.hidden) return;
        try {
            var url = 'https://api.binance.com/api/v3/ticker/24hr?symbols=' + encodeURIComponent('["BTCUSDT","ETHUSDT","SOLUSDT","SUIUSDT","BNBUSDT"]');
            var r = await fetch(url);
            if (!r.ok) throw new Error('HTTP ' + r.status);
            var arr = await r.json();
            arr.forEach(function (item) {
                var k = item.symbol.replace('USDT', '').toLowerCase();
                if (latestCrypto[k]) {
                    latestCrypto[k].usd = parseFloat(item.lastPrice);
                    latestCrypto[k].change_24h = parseFloat(item.priceChangePercent);
                }
            });
            cryptoBackoff = 60000;
            renderCryptoUI();
        } catch (e) {
            try {
                var cg = await fetch('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,solana,sui,binancecoin&vs_currencies=usd&include_24hr_change=true');
                if (cg.ok) {
                    var d = await cg.json();
                    var mp = { bitcoin: 'btc', ethereum: 'eth', solana: 'sol', sui: 'sui', binancecoin: 'bnb' };
                    Object.keys(mp).forEach(function (id) {
                        var k = mp[id];
                        if (d[id] && latestCrypto[k]) {
                            latestCrypto[k].usd = d[id].usd;
                            latestCrypto[k].change_24h = d[id].usd_24h_change || 0;
                        }
                    });
                    renderCryptoUI();
                } else {
                    cryptoBackoff = Math.min(cryptoBackoff * 2, 300000);
                }
            } catch (e2) { cryptoBackoff = Math.min(cryptoBackoff * 2, 300000); }
        }
        setTimeout(syncPrices, cryptoBackoff);
    }
    renderCryptoUI();
    setTimeout(syncPrices, 1500);

    // Lazy TradingView Widget Init (only on pages containing #whale-master-terminal)
    var tvRoot = document.getElementById('whale-master-terminal');
    if (tvRoot) {
        var tvLoaded = false;
        new IntersectionObserver(function (entries, obs) {
            if (!entries[0].isIntersecting || tvLoaded) return;
            function tryTV() {
                if (typeof TradingView !== 'undefined') {
                    tvLoaded = true;
                    obs.disconnect();
                    new TradingView.widget({
                        width: '100%', height: '100%', symbol: 'BINANCE:BTCUSDT',
                        interval: '60', theme: 'dark', style: '1', container_id: 'whale-master-terminal'
                    });
                } else { setTimeout(tryTV, 300); }
            }
            tryTV();
        }, { rootMargin: '250px' }).observe(tvRoot);
    }

    // Performance-Safe Three.js Engine (only mounts canvases present on current page)
    var prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function waitForThree(cb) {
        if (prefersReduced) return;
        if (typeof THREE !== 'undefined') { cb(); return; }
        setTimeout(function () { waitForThree(cb); }, 250);
    }

    var plantCv = document.getElementById('oil-gas-plant-canvas');
    var bgCv = document.getElementById('vortex-canvas');
    if (plantCv || (bgCv && window.innerWidth >= 900)) {
        waitForThree(function () {
            if (bgCv && window.innerWidth >= 900) {
                var bgSc = new THREE.Scene();
                var bgCam = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 600);
                bgCam.position.z = 70;
                var bgRen = new THREE.WebGLRenderer({ canvas: bgCv, alpha: true, antialias: false, powerPreference: 'low-power' });
                bgRen.setSize(window.innerWidth, window.innerHeight);
                bgRen.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
                var nCnt = 180;
                var nPos = new Float32Array(nCnt * 3);
                for (var i = 0; i < nCnt; i++) {
                    nPos[i * 3] = (Math.random() - 0.5) * 220;
                    nPos[i * 3 + 1] = (Math.random() - 0.5) * 180;
                    nPos[i * 3 + 2] = (Math.random() - 0.5) * 120;
                }
                var nGeo = new THREE.BufferGeometry();
                nGeo.setAttribute('position', new THREE.BufferAttribute(nPos, 3));
                var pts = new THREE.Points(nGeo, new THREE.PointsMaterial({ color: 0x38bdf8, size: 1.4, transparent: true, opacity: 0.38 }));
                bgSc.add(pts);
                window.addEventListener('resize', function () {
                    bgCam.aspect = window.innerWidth / window.innerHeight;
                    bgCam.updateProjectionMatrix();
                    bgRen.setSize(window.innerWidth, window.innerHeight);
                }, { passive: true });
                (function animBg() {
                    requestAnimationFrame(animBg);
                    if (document.hidden) return;
                    pts.rotation.y += 0.00045;
                    bgRen.render(bgSc, bgCam);
                })();
            }

            if (plantCv) {
                var plantMounted = false;
                var plantVisible = false;
                new IntersectionObserver(function (entries) {
                    plantVisible = entries[0].isIntersecting;
                    if (plantVisible && !plantMounted) {
                        plantMounted = true;
                        mountOilGasPlant3D(plantCv, function () { return plantVisible; });
                    }
                }, { rootMargin: '250px', threshold: 0.02 }).observe(plantCv);
            }
        });
    }

    function mountOilGasPlant3D(canvas, isVisibleFn) {
        var scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(0x030916, 0.009);
        var camera = new THREE.PerspectiveCamera(46, (canvas.clientWidth || 900) / (canvas.clientHeight || 480), 0.5, 400);
        var renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
        renderer.setSize(canvas.clientWidth || 900, canvas.clientHeight || 480);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));

        scene.add(new THREE.AmbientLight(0x64748b, 1.2));
        var keyLight = new THREE.DirectionalLight(0xfff3d6, 1.45);
        keyLight.position.set(45, 65, 40);
        scene.add(keyLight);
        var rimLight = new THREE.DirectionalLight(0x00d2ff, 0.95);
        rimLight.position.set(-45, 35, -35);
        scene.add(rimLight);
        var flareLight = new THREE.PointLight(0xff6b00, 3.2, 65);
        flareLight.position.set(-22, 30, -14);
        scene.add(flareLight);

        var grid = new THREE.GridHelper(160, 40, 0x0ea5e9, 0x0f253d);
        grid.position.y = -8;
        scene.add(grid);

        var plant = new THREE.Group();
        scene.add(plant);

        var steelDark = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.72, roughness: 0.35 });
        var steelLight = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.82, roughness: 0.25 });
        var lngWhite = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, metalness: 0.35, roughness: 0.3 });
        var safetyYellow = new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.5, roughness: 0.4 });
        var pipeOilMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, emissive: 0x451a03, metalness: 0.6, roughness: 0.3 });
        var pipeGasMat = new THREE.MeshStandardMaterial({ color: 0x00d2ff, emissive: 0x083344, metalness: 0.6, roughness: 0.3 });
        var pipeCoolMat = new THREE.MeshStandardMaterial({ color: 0x39ff14, emissive: 0x052e16, metalness: 0.5, roughness: 0.35 });

        var deck = new THREE.Mesh(new THREE.BoxGeometry(58, 2.2, 32), steelDark);
        plant.add(deck);
        var deckEdge = new THREE.Mesh(new THREE.BoxGeometry(58.4, 0.35, 32.4), safetyYellow);
        deckEdge.position.y = 1.15;
        plant.add(deckEdge);
        [[-24, -12], [24, -12], [-24, 12], [24, 12], [0, -12], [0, 12]].forEach(function (p) {
            var leg = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.8, 12, 12), steelDark);
            leg.position.set(p[0], -6, p[1]);
            plant.add(leg);
        });

        [{ x: -16, z: -6, r: 2.1, h: 19 }, { x: -10, z: -8, r: 1.7, h: 15 }, { x: -5, z: -6, r: 1.4, h: 12.5 }].forEach(function (t) {
            var col = new THREE.Mesh(new THREE.CylinderGeometry(t.r, t.r, t.h, 20), steelLight);
            col.position.set(t.x, t.h / 2 + 1.1, t.z);
            plant.add(col);
            var cap = new THREE.Mesh(new THREE.SphereGeometry(t.r, 16, 12), steelLight);
            cap.position.set(t.x, t.h + 1.1, t.z);
            plant.add(cap);
            for (var ry = 5; ry < t.h; ry += 4.2) {
                var ring = new THREE.Mesh(new THREE.TorusGeometry(t.r + 0.55, 0.14, 8, 24), safetyYellow);
                ring.rotation.x = Math.PI / 2;
                ring.position.set(t.x, ry + 1.1, t.z);
                plant.add(ring);
            }
        });

        var flareBase = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 1.2, 28, 10), steelDark);
        flareBase.position.set(-22, 15, -13);
        flareBase.rotation.z = 0.12;
        plant.add(flareBase);
        var flame = new THREE.Mesh(new THREE.ConeGeometry(1.5, 4.5, 12), new THREE.MeshBasicMaterial({ color: 0xff7b00 }));
        flame.position.set(-23.7, 30.2, -13);
        plant.add(flame);
        var flameCore = new THREE.Mesh(new THREE.ConeGeometry(0.8, 2.8, 10), new THREE.MeshBasicMaterial({ color: 0xffe066 }));
        flameCore.position.set(-23.7, 29.6, -13);
        plant.add(flameCore);

        [6, 14.5, 23].forEach(function (tx) {
            var tank = new THREE.Mesh(new THREE.SphereGeometry(3.6, 24, 18), lngWhite);
            tank.position.set(tx, 6.2, -6);
            plant.add(tank);
            var band = new THREE.Mesh(new THREE.TorusGeometry(3.68, 0.16, 8, 28), pipeGasMat);
            band.rotation.x = Math.PI / 2;
            band.position.set(tx, 6.2, -6);
            plant.add(band);
            for (var a = 0; a < 4; a++) {
                var ang = (a * Math.PI) / 2 + Math.PI / 4;
                var post = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.28, 5.2, 8), steelDark);
                post.position.set(tx + Math.cos(ang) * 2.6, 3.6, -6 + Math.sin(ang) * 2.6);
                plant.add(post);
            }
        });

        [-14, -6, 2].forEach(function (sx) {
            var vessel = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 6.8, 18), steelLight);
            vessel.rotation.z = Math.PI / 2;
            vessel.position.set(sx, 3.6, 8);
            plant.add(vessel);
            var cap1 = new THREE.Mesh(new THREE.SphereGeometry(1.5, 14, 12), steelLight);
            cap1.position.set(sx - 3.4, 3.6, 8);
            plant.add(cap1);
            var cap2 = cap1.clone();
            cap2.position.set(sx + 3.4, 3.6, 8);
            plant.add(cap2);
            [-2.2, 2.2].forEach(function (dx) {
                var cradle = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.2, 2.4), steelDark);
                cradle.position.set(sx + dx, 2.0, 8);
                plant.add(cradle);
            });
        });

        for (var px = -18; px <= 22; px += 8) {
            var frameL = new THREE.Mesh(new THREE.BoxGeometry(0.45, 7, 0.45), steelDark);
            frameL.position.set(px, 4.5, -0.5);
            plant.add(frameL);
            var frameR = frameL.clone();
            frameR.position.set(px, 4.5, 3.2);
            plant.add(frameR);
            var cross = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.4, 4.2), safetyYellow);
            cross.position.set(px, 7.6, 1.35);
            plant.add(cross);
        }
        var mainOilPipe = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 44, 12), pipeOilMat);
        mainOilPipe.rotation.z = Math.PI / 2; mainOilPipe.position.set(2, 8.1, 0.2); plant.add(mainOilPipe);
        var mainGasPipe = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 44, 12), pipeGasMat);
        mainGasPipe.rotation.z = Math.PI / 2; mainGasPipe.position.set(2, 8.1, 1.35); plant.add(mainGasPipe);
        var mainCoolPipe = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 44, 12), pipeCoolMat);
        mainCoolPipe.rotation.z = Math.PI / 2; mainCoolPipe.position.set(2, 8.1, 2.45); plant.add(mainCoolPipe);

        var pulses = [];
        [{ z: 0.2, color: 0xfde047, dir: 1 }, { z: 1.35, color: 0x38bdf8, dir: 1 }, { z: 2.45, color: 0x39ff14, dir: -1 }].forEach(function (line) {
            for (var k = 0; k < 5; k++) {
                var orb = new THREE.Mesh(new THREE.SphereGeometry(0.58, 10, 10), new THREE.MeshBasicMaterial({ color: line.color }));
                orb.position.set(-19 + k * 9.5, 8.1, line.z);
                orb.userData = { dir: line.dir, speed: 0.14 };
                plant.add(orb);
                pulses.push(orb);
            }
        });

        var ctrlBldg = new THREE.Mesh(new THREE.BoxGeometry(11, 7.5, 8.5), new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.5, roughness: 0.45 }));
        ctrlBldg.position.set(19, 4.85, 8.5);
        plant.add(ctrlBldg);
        var winStrip = new THREE.Mesh(new THREE.BoxGeometry(9.2, 1.2, 0.2), new THREE.MeshBasicMaterial({ color: 0x38bdf8 }));
        winStrip.position.set(19, 6.8, 12.82);
        plant.add(winStrip);

        var heliPad = new THREE.Mesh(new THREE.CylinderGeometry(5.6, 5.6, 0.5, 8), new THREE.MeshStandardMaterial({ color: 0x1e3a5f, metalness: 0.4, roughness: 0.6 }));
        heliPad.position.set(19, 9.0, 8.5);
        plant.add(heliPad);
        var heliRing = new THREE.Mesh(new THREE.TorusGeometry(4.3, 0.16, 8, 28), safetyYellow);
        heliRing.rotation.x = Math.PI / 2; heliRing.position.set(19, 9.3, 8.5); plant.add(heliRing);
        var hBar1 = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.15, 3.2), new THREE.MeshBasicMaterial({ color: 0xffffff }));
        hBar1.position.set(17.9, 9.32, 8.5); plant.add(hBar1);
        var hBar2 = hBar1.clone(); hBar2.position.set(20.1, 9.32, 8.5); plant.add(hBar2);
        var hCross = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.15, 0.45), new THREE.MeshBasicMaterial({ color: 0xffffff }));
        hCross.position.set(19, 9.32, 8.5); plant.add(hCross);

        var orbit = { theta: 0.65, phi: 0.98, radius: 66, targetX: 0, targetY: 5, targetZ: 0 };
        var goal = { theta: 0.65, phi: 0.98, radius: 66, targetX: 0, targetY: 5, targetZ: 0 };
        var autoSpin = true;
        var dragging = false;
        var prevX = 0, prevY = 0;

        var presets = {
            overview: { theta: 0.65, phi: 0.98, radius: 66, targetX: 0, targetY: 5, targetZ: 0, title: 'Full Offshore FPSO / FLNG Process Deck', desc: 'Conceptual 3D plant layout showing 3-phase separators, fractionation columns, overhead color-coded piping (Amber = Crude Oil, Cyan = Gas/LNG, Green = Utility/Cooling), cryogenic LNG spheres, flare stack, control room, and helideck.' },
            towers: { theta: 2.35, phi: 1.05, radius: 34, targetX: -14, targetY: 13, targetZ: -8, title: 'Fractionation Columns & Elevated Flare Stack', desc: 'Multi-stage vertical distillation columns separate hydrocarbon fractions while the angled flare boom safely burns emergency relief gas away from deck modules.' },
            lng: { theta: 0.45, phi: 1.0, radius: 30, targetX: 14.5, targetY: 6, targetZ: -6, title: 'Cryogenic Spherical LNG Storage Tanks', desc: 'Insulated pressurized spherical storage tanks hold liquefied natural gas at -162°C after liquefaction, supported by steel legs and gas transfer manifolds.' },
            manifold: { theta: 0.05, phi: 1.08, radius: 30, targetX: -4, targetY: 5, targetZ: 5, title: '3-Phase Separators & Overhead Pipe Rack', desc: 'Horizontal separator vessels divide well fluids into crude oil, natural gas, and produced water before routing streams across the overhead pipe rack.' },
            helideck: { theta: -0.55, phi: 0.95, radius: 28, targetX: 19, targetY: 7, targetZ: 8.5, title: 'Central Control Module & Offshore Helideck', desc: 'Houses process control instrumentation, safety shutdown systems, and crew logistics access via the elevated octagonal helideck.' }
        };

        plantControlAPI.setView = function (key) {
            var p = presets[key];
            if (!p) return;
            autoSpin = false;
            var sb = document.getElementById('plant-spin-btn');
            if (sb) sb.classList.remove('active');
            goal.theta = p.theta; goal.phi = p.phi; goal.radius = p.radius;
            goal.targetX = p.targetX; goal.targetY = p.targetY; goal.targetZ = p.targetZ;
            var tEl = document.getElementById('plant-unit-title');
            var dEl = document.getElementById('plant-unit-desc');
            if (tEl) tEl.textContent = p.title;
            if (dEl) dEl.textContent = p.desc;
        };
        plantControlAPI.toggleSpin = function () {
            autoSpin = !autoSpin;
            var sb = document.getElementById('plant-spin-btn');
            if (sb) sb.classList.toggle('active', autoSpin);
        };

        function onDown(x, y) { dragging = true; prevX = x; prevY = y; autoSpin = false; canvas.style.cursor = 'grabbing'; }
        function onMove(x, y) {
            if (!dragging) return;
            goal.theta -= (x - prevX) * 0.008;
            goal.phi = Math.max(0.35, Math.min(1.42, goal.phi - (y - prevY) * 0.006));
            prevX = x; prevY = y;
        }
        function onUp() { dragging = false; canvas.style.cursor = 'grab'; }

        canvas.addEventListener('mousedown', function (e) { onDown(e.clientX, e.clientY); });
        window.addEventListener('mousemove', function (e) { onMove(e.clientX, e.clientY); }, { passive: true });
        window.addEventListener('mouseup', onUp);
        canvas.addEventListener('touchstart', function (e) { if (e.touches[0]) onDown(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true });
        canvas.addEventListener('touchmove', function (e) { if (e.touches[0]) onMove(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true });
        canvas.addEventListener('touchend', onUp);
        window.addEventListener('resize', function () {
            if (!canvas.clientWidth || !canvas.clientHeight) return;
            camera.aspect = canvas.clientWidth / canvas.clientHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(canvas.clientWidth, canvas.clientHeight);
        }, { passive: true });

        var clock = new THREE.Clock();
        (function animPlant() {
            requestAnimationFrame(animPlant);
            if (!isVisibleFn() || document.hidden) return;
            var t = clock.getElapsedTime();
            if (autoSpin) goal.theta += 0.0032;
            orbit.theta += (goal.theta - orbit.theta) * 0.07;
            orbit.phi += (goal.phi - orbit.phi) * 0.07;
            orbit.radius += (goal.radius - orbit.radius) * 0.07;
            orbit.targetX += (goal.targetX - orbit.targetX) * 0.07;
            orbit.targetY += (goal.targetY - orbit.targetY) * 0.07;
            orbit.targetZ += (goal.targetZ - orbit.targetZ) * 0.07;
            camera.position.set(
                orbit.targetX + orbit.radius * Math.sin(orbit.phi) * Math.sin(orbit.theta),
                orbit.targetY + orbit.radius * Math.cos(orbit.phi),
                orbit.targetZ + orbit.radius * Math.sin(orbit.phi) * Math.cos(orbit.theta)
            );
            camera.lookAt(orbit.targetX, orbit.targetY, orbit.targetZ);
            var flicker = 1 + Math.sin(t * 14) * 0.14 + Math.cos(t * 23) * 0.08;
            flame.scale.set(flicker, 0.9 + flicker * 0.25, flicker);
            flareLight.intensity = 2.6 + flicker * 1.1;
            for (var pi = 0; pi < pulses.length; pi++) {
                var o = pulses[pi];
                o.position.x += o.userData.dir * o.userData.speed;
                if (o.position.x > 23) o.position.x = -19;
                if (o.position.x < -19) o.position.x = 23;
            }
            renderer.render(scene, camera);
        })();
    }
});
