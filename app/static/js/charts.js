/**
 * charts.js - LightweightCharts Logic
 */

window.chartSync = new Set();
window.indicators = {}; // { chartId: { type_period: series } }

function calculateMA(data, period) {
    let result = [];
    for (let i = 0; i < data.length; i++) {
        if (i < period - 1) {
            result.push({ time: data[i].time, value: NaN });
            continue;
        }
        let sum = 0;
        for (let j = 0; j < period; j++) {
            sum += data[i - j].close || data[i - j].value;
        }
        result.push({ time: data[i].time, value: sum / period });
    }
    return result.filter(d => !isNaN(d.value));
}

function calculateRSI(data, period) {
    let result = [];
    let gains = 0;
    let losses = 0;

    for (let i = 1; i < data.length; i++) {
        let diff = (data[i].close || data[i].value) - (data[i - 1].close || data[i - 1].value);
        if (i <= period) {
            if (diff > 0) gains += diff;
            else losses -= diff;
            if (i === period) {
                let rs = gains / losses;
                result.push({ time: data[i].time, value: 100 - (100 / (1 + rs)) });
            } else {
                result.push({ time: data[i].time, value: NaN });
            }
        } else {
            let gain = diff > 0 ? diff : 0;
            let loss = diff < 0 ? -diff : 0;
            gains = (gains * (period - 1) + gain) / period;
            losses = (losses * (period - 1) + loss) / period;
            let rs = gains / losses;
            result.push({ time: data[i].time, value: 100 - (100 / (1 + rs)) });
        }
    }
    return result.filter(d => !isNaN(d.value));
}

function initChart() {
    const container = document.getElementById('chart-container');
    if (!container) return;

    window.chart = LightweightCharts.createChart(container, {
        layout: {
            background: { type: 'solid', color: 'transparent' },
            textColor: '#888',
            fontFamily: 'Outfit, sans-serif'
        },
        grid: {
            vertLines: { color: 'rgba(255,255,255,0.05)' },
            horzLines: { color: 'rgba(255,255,255,0.05)' }
        },
        width: container.clientWidth,
        height: 480 - 35, // Subtracting header height
        crosshair: { mode: LightweightCharts.CrosshairMode.Normal }
    });

    window.candleSeries = window.chart.addCandlestickSeries({
        upColor: '#2ea043', downColor: '#da3633', borderVisible: false,
        wickUpColor: '#2ea043', wickDownColor: '#da3633'
    });

    window.addEventListener('resize', resizeAllCharts);
}

function resizeAllCharts() {
    const workspace = document.getElementById('chart-workspace');
    if (!workspace) return;

    const w = workspace.clientWidth;
    const h = workspace.clientHeight;
    const isSplit = workspace.classList.contains('chart-grid-2');
    const isQuad = workspace.classList.contains('chart-grid-4');

    if (window.chart) {
        window.chart.resize(isSplit || isQuad ? w / 2 : w, isQuad ? h / 2 : h);
    }
    if (window.chart2) {
        window.chart2.resize(w / 2, isQuad ? h / 2 : h);
    }
    if (window.chart3) {
        window.chart3.resize(w / 2, h / 2);
    }
    if (window.chart4) {
        window.chart4.resize(w / 2, h / 2);
    }
}

function initChart2() {
    const container = document.getElementById('chart-container-2');
    if (!container) return;

    window.chart2 = LightweightCharts.createChart(container, {
        width: container.clientWidth,
        height: 480 - 35,
        layout: {
            background: { type: 'solid', color: 'transparent' },
            textColor: '#d1d4dc',
            fontFamily: 'Outfit, sans-serif'
        },
        grid: {
            vertLines: { color: 'rgba(42, 46, 57, 0.5)' },
            horzLines: { color: 'rgba(42, 46, 57, 0.5)' }
        },
        crosshair: { mode: LightweightCharts.CrosshairMode.Normal },
        priceScale: { borderColor: 'rgba(197, 203, 206, 0.8)' },
        timeScale: { borderColor: 'rgba(197, 203, 206, 0.8)', timeVisible: true, secondsVisible: false },
    });

    window.candleSeries2 = window.chart2.addCandlestickSeries({
        upColor: '#2ea043', downColor: '#da3633', borderDownColor: '#da3633',
        borderUpColor: '#2ea043', wickDownColor: '#da3633', wickUpColor: '#2ea043',
    });
}

function initChart3() {
    const container = document.getElementById('chart-container-3');
    if (!container) return;
    window.chart3 = LightweightCharts.createChart(container, {
        layout: { background: { type: 'solid', color: 'transparent' }, textColor: '#888', fontFamily: 'Outfit, sans-serif' },
        grid: { vertLines: { color: 'rgba(255,255,255,0.05)' }, horzLines: { color: 'rgba(255,255,255,0.05)' } },
        width: container.clientWidth,
        height: 200,
        crosshair: { mode: LightweightCharts.CrosshairMode.Normal }
    });
    window.candleSeries3 = window.chart3.addCandlestickSeries({ upColor: '#2ea043', downColor: '#da3633', borderVisible: false });
}

function initChart4() {
    const container = document.getElementById('chart-container-4');
    if (!container) return;
    window.chart4 = LightweightCharts.createChart(container, {
        layout: { background: { type: 'solid', color: 'transparent' }, textColor: '#888', fontFamily: 'Outfit, sans-serif' },
        grid: { vertLines: { color: 'rgba(255,255,255,0.05)' }, horzLines: { color: 'rgba(255,255,255,0.05)' } },
        width: container.clientWidth,
        height: 200,
        crosshair: { mode: LightweightCharts.CrosshairMode.Normal }
    });
    window.candleSeries4 = window.chart4.addCandlestickSeries({ upColor: '#2ea043', downColor: '#da3633', borderVisible: false });
}

function toggleLayout(type) {
    const workspace = document.getElementById('chart-workspace');
    const c2 = document.getElementById('chart-container-2');
    const c3 = document.getElementById('chart-container-3');
    const c4 = document.getElementById('chart-container-4');

    // Reset visibility
    [c2, c3, c4].forEach(c => c.style.display = 'none');

    if (type === 'quad') {
        workspace.className = 'chart-grid-4';
        [c2, c3, c4].forEach(c => c.style.display = 'block');
        if (!window.chart2) initChart2();
        if (!window.chart3) initChart3();
        if (!window.chart4) initChart4();
        if (typeof log === 'function') log("Switched to Quad-Grid View", "success");
    } else if (type === 'split') {
        workspace.className = 'chart-grid-2';
        c2.style.display = 'block';
        if (!window.chart2) initChart2();
        if (typeof log === 'function') log("Switched to Split View", "success");
    } else {
        workspace.className = 'chart-grid-1';
        if (typeof log === 'function') log("Switched to Single View");
    }

    // Force resize based on new grid dimensions
    setTimeout(resizeAllCharts, 50);
}

function toggleIndicator(id, type, period, e) {
    const key = `${type}_${period}`;
    const chartVar = id === 1 ? window.chart : window[`chart${id}`];
    const seriesVar = id === 1 ? window.candleSeries : window[`candleSeries${id}`];

    if (!chartVar || !seriesVar) return;

    if (!window.indicators[id]) window.indicators[id] = {};

    if (window.indicators[id][key]) {
        chartVar.removeSeries(window.indicators[id][key]);
        delete window.indicators[id][key];
        const target = e ? e.target : event.target;
        if (target) target.classList.remove('active');
    } else {
        const colors = {
            'SMA': '#2196F3',
            'EMA': '#FF9800',
            'RSI': '#4CAF50',
            'LWMA': '#E91E63'
        };
        const lineSeries = chartVar.addLineSeries({
            color: colors[type] || '#ffffff',
            lineWidth: 2,
            title: key
        });

        // Use visible data to calculate
        const data = seriesVar.data();
        if (data && data.length > period) {
            let maData = [];
            if (type === 'RSI') maData = calculateRSI(data, period);
            else maData = calculateMA(data, period);

            lineSeries.setData(maData);
            window.indicators[id][key] = lineSeries;
            const target = e ? e.target : event.target;
            if (target) target.classList.add('active');
        } else {
            if (typeof showToast === 'function') showToast("Insufficient data for indicator", "info");
            chartVar.removeSeries(lineSeries);
        }
    }
}

function toggleSync(id) {
    const btn = document.getElementById(`sync-btn-${id}`);
    if (window.chartSync.has(id)) {
        window.chartSync.delete(id);
        btn.classList.remove('active');
    } else {
        window.chartSync.add(id);
        btn.classList.add('active');
    }
}
