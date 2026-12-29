/* =====================================================================
   DAILYPOST365 V113.0 — SHARED CORE UI RUNTIME (CACHED IMMUTABLY)
   Day/Night/Gold Themes, Ctrl+K Search, Single-Player YT Facade,
   USD/AED Crypto Backoff Sync, Local Timezone Kickoffs & Scoreboard Tabs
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

// 3-Mode Theme Switcher: Night (Default Broadcast) -> Day (Crisp Daylight) -> Gold (VIP)
function applyZenithTheme(mode) {
    var html = document.documentElement;
    var lbl = document.getElementById('theme-switch-label');
    var icon = document.getElementById('theme-switch-icon');
    html.classList.remove('zenith-gold', 'zenith-day');
    if (mode === 'day') {
        html.classList.add('zenith-day');
        if (lbl) lbl.textContent = 'Day';
        if (icon) icon.className = 'fas fa-sun';
    } else if (mode === 'gold') {
        html.classList.add('zenith-gold');
        if (lbl) lbl.textContent = 'Gold';
        if (icon) icon.className = 'fas fa-crown';
    } else {
        if (lbl) lbl.textContent = 'Night';
        if (icon) icon.className = 'fas fa-moon';
    }
}
function toggleZenithTheme() {
    var html = document.documentElement;
    var next = 'day';
    if (html.classList.contains('zenith-day')) next = 'gold';
    else if (html.classList.contains('zenith-gold')) next = 'night';
    applyZenithTheme(next);
    try { localStorage.setItem('dp365_zenith_theme', next); } catch (e) {}
    if (window.DP365_3D && typeof window.DP365_3D.syncSiteTheme === 'function') {
        window.DP365_3D.syncSiteTheme(next);
    }
}
(function () {
    try {
        var saved = localStorage.getItem('dp365_zenith_theme');
        if (saved) applyZenithTheme(saved);
    } catch (e) {}
})();

// Single-Active-Player Lite YouTube Facade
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

// On-Site Search Modal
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
        box.innerHTML = '<div style="padding:20px; color:#94a3b8; font-size:0.86rem;">No matches found. Try Cricket 3D, Football 3D, Oil & Gas Plant, FPSO, FLNG, Crypto, Studios, or Cricket Strategy App.</div>';
        return;
    }
    box.innerHTML = matches.map(function (it) {
        return '<a class="search-result-row" href="' + it.href + '" onclick="closeSearchModal()">' +
            '<div><div style="font-weight:700; font-size:0.86rem;">' + it.title.replace(/</g, '&lt;') + '</div>' +
            '<div style="font-size:0.72rem; color:#94a3b8;">' + it.category.replace(/</g, '&lt;') + '</div></div>' +
            '<span style="font-size:0.7rem; color:#10b981; font-weight:800; text-transform:uppercase;">Open &rarr;</span></a>';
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

window.addEventListener('DOMContentLoaded', function () {
    var sInp = document.getElementById('dp-search-input');
    if (sInp) sInp.addEventListener('input', function () { renderSearchResults(sInp.value); });
    var params = new URLSearchParams(window.location.search);
    if (params.get('q')) openSearchModal(params.get('q'));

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
                } else { cryptoBackoff = Math.min(cryptoBackoff * 2, 300000); }
            } catch (e2) { cryptoBackoff = Math.min(cryptoBackoff * 2, 300000); }
        }
        setTimeout(syncPrices, cryptoBackoff);
    }
    renderCryptoUI();
    setTimeout(syncPrices, 1500);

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
                        interval: '60', theme: document.documentElement.classList.contains('zenith-day') ? 'light' : 'dark',
                        style: '1', container_id: 'whale-master-terminal'
                    });
                } else { setTimeout(tryTV, 300); }
            }
            tryTV();
        }, { rootMargin: '250px' }).observe(tvRoot);
    }
});
