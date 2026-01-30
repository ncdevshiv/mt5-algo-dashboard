/**
 * app.js - Main Application Logic
 */

window.currentSymbol = '';
window.chartSymbols = {}; // { 1: 'EURUSD', 2: 'GBPUSD'... }
window.isInitializing = false;
window.accountState = {};
window.reconnectDelay = 1000;

let lastFrameTime = performance.now();
let frameCount = 0;
function updatePerfStats() {
    frameCount++;
    const now = performance.now();
    if (now - lastFrameTime >= 1000) {
        const fps = Math.round((frameCount * 1000) / (now - lastFrameTime));
        const perfEl = document.getElementById('perf-stats');
        if (perfEl) perfEl.innerText = `L: ${fps}ms | ${fps} FPS`;
        frameCount = 0;
        lastFrameTime = now;
    }
    requestAnimationFrame(updatePerfStats);
}
requestAnimationFrame(updatePerfStats);

function showToast(msg, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${msg}</span>`;

    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('fade-out');
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function log(msg, type = 'info') {
    const consoleLogs = document.getElementById('console-logs');
    if (!consoleLogs) return;
    const div = document.createElement('div');
    div.style.color = type === 'error' ? 'var(--danger)' : (type === 'success' ? 'var(--success)' : 'var(--text-muted)');
    div.innerText = `[${new Date().toLocaleTimeString()}] ${msg}`;
    consoleLogs.prepend(div);
    if (consoleLogs.children.length > 50) consoleLogs.lastChild.remove();

    // Also show toast for success/error
    if (type !== 'info') showToast(msg, type);
}

function clearConsole() {
    const consoleLogs = document.getElementById('console-logs');
    if (consoleLogs) consoleLogs.innerHTML = '';
}

function showTab(viewId) {
    document.querySelectorAll('.view-section').forEach(el => el.style.display = 'none');
    const target = document.getElementById(viewId);
    if (target) target.style.display = 'block';

    document.querySelectorAll('.tabs > div > .tab-btn').forEach(el => el.classList.remove('active'));
    if (event && event.target && event.target.tagName === 'BUTTON') {
        event.target.classList.add('active');
    }

    if (viewId === 'trade-view' && window.chart) {
        setTimeout(() => window.chart.resize(
            document.getElementById('chart-container').clientWidth,
            480 - 35
        ), 100);
    }
}

function showSubTab(tabId, event) {
    document.querySelectorAll('.sub-tab').forEach(el => el.style.display = 'none');
    const target = document.getElementById(tabId);
    if (target) target.style.display = 'block';

    event.currentTarget.parentElement.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    event.currentTarget.classList.add('active');
}

async function changeSymbol(symbol, id = 1) {
    if (!symbol || window.chartSymbols[id] === symbol) return;

    // Guard against recursion
    window.chartSymbols[id] = symbol;

    if (id === 1) {
        window.currentSymbol = symbol;
        const symInput = document.getElementById('trade-symbol');
        if (symInput) symInput.value = symbol;
        const overlay = document.getElementById('chart-overlay');
        if (overlay) overlay.innerText = symbol;
        if (typeof connectStream === 'function') connectStream();
    }

    const chartVar = id === 1 ? window.chart : window[`chart${id}`];
    const seriesVar = id === 1 ? window.candleSeries : window[`candleSeries${id}`];

    if (!chartVar || !seriesVar) return;

    const data = await fetchHistory(symbol);
    if (data && !data.error) {
        const chartData = data.map(d => ({
            time: new Date(d.time).getTime() / 1000,
            open: d.open, high: d.high, low: d.low, close: d.close
        }));
        seriesVar.setData(chartData);
        chartVar.timeScale().fitContent();

        // Linked Charts logic
        if (window.chartSync && window.chartSync.has(id)) {
            for (let otherId of window.chartSync) {
                if (otherId !== id) {
                    changeSymbol(symbol, otherId);
                }
            }
        }

        // Ensure all active charts are streamed
        if (typeof connectStream === 'function') connectStream();

        // Indicators recalculation
        if (window.indicators && window.indicators[id]) {
            Object.keys(window.indicators[id]).forEach(key => {
                const [type, period] = key.split('_');
                const maData = calculateMA(chartData, parseInt(period));
                window.indicators[id][key].setData(maData);
            });
        }
    }
}


async function initializeApp() {
    if (window.isInitializing) return;
    window.isInitializing = true;

    window.chartSymbols = { 1: '', 2: '', 3: '', 4: '' };
    if (typeof initChart === 'function') initChart();
    if (typeof connectMaster === 'function') connectMaster();

    try {
        const [symbols, settings] = await Promise.all([
            fetchSymbols(),
            fetch('/api/settings').then(res => res.json())
        ]);

        if (settings && settings.defaults) {
            const volInput = document.getElementById('order-volume');
            if (volInput) volInput.value = settings.defaults.volume || 0.10;
        }

        if (Array.isArray(symbols) && symbols.length > 0) {
            const target = symbols[0].name;
            await changeSymbol(target);
        }
    } catch (e) {
        console.error("Auto-init failed", e);
    } finally {
        window.isInitializing = false;
    }
}

// Global click listener for search dropdown
document.addEventListener('click', (e) => {
    if (!e.target.closest('.search-box')) {
        const results = document.getElementById('search-results');
        if (results) results.innerHTML = '';
    }
});

// Start the app
document.addEventListener('DOMContentLoaded', initializeApp);
