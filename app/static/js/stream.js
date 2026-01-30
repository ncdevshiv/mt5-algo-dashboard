/**
 * stream.js - WebSocket Management
 */

function connectMaster() {
    if (window.masterWs) window.masterWs.close();
    window.masterWs = new WebSocket(`ws://${location.host}/api/ws/master`);

    window.masterWs.onopen = () => {
        const statusEl = document.getElementById('master-status');
        if (statusEl) {
            statusEl.innerText = "EVENT STREAM: ACTIVE";
            statusEl.style.background = 'var(--success)';
        }
        if (typeof log === 'function') log("Master Event Stream connected", 'success');
    };

    window.masterWs.onmessage = (e) => {
        const data = JSON.parse(e.data);
        if (data.type === 'state_update') {
            if (typeof updateAccountUI === 'function') updateAccountUI(data.account);
            if (typeof updatePositionsUI === 'function') updatePositionsUI(data.positions);
            if (typeof updateOrdersUI === 'function') updateOrdersUI(data.orders);
            window.accountState = data.account;
            if (typeof log === 'function') log(`State update: ${data.positions.length} positions, ${data.orders.length} orders`);
        }
    };

    window.masterWs.onclose = () => {
        const statusEl = document.getElementById('master-status');
        if (statusEl) {
            statusEl.innerText = "EVENT STREAM: RECONNECTING...";
            statusEl.style.background = 'var(--danger)';
        }
        setTimeout(connectMaster, 3000);
    };
}

window.activeTicks = new Set();
window.tickWs = null;

function connectStream() {
    // Collect all unique symbols from active charts AND the Market Watch sidebar
    const chartSymbols = Object.values(window.chartSymbols).filter(s => !!s);
    const sidebarSymbols = Array.from(document.querySelectorAll('[id^="bid-"]')).map(el => el.id.replace('bid-', ''));

    const symbols = Array.from(new Set([...chartSymbols, ...sidebarSymbols])).filter(s => !!s);
    if (symbols.length === 0) return;

    const symbolsKey = symbols.sort().join(',');
    if (window.currentSymbolsKey === symbolsKey && window.tickWs && window.tickWs.readyState === WebSocket.OPEN) return;

    if (window.tickWs) {
        console.log(`Updating tick stream to: ${symbolsKey}`);
        window.tickWs.onclose = null;
        window.tickWs.close();
    }

    window.currentSymbolsKey = symbolsKey;
    window.tickWs = new WebSocket(`ws://${location.host}/api/ws/ticks/${symbolsKey}`);

    window.tickWs.onopen = () => {
        window.reconnectDelay = 1000;
        const statusEl = document.getElementById('connection-status');
        if (statusEl) {
            statusEl.innerText = symbols.length > 1 ? `LIVE: ${symbols.length} ASSETS` : `LIVE: ${symbols[0]}`;
            statusEl.style.background = 'var(--success)';
        }
    };

    window.tickWs.onmessage = (e) => {
        const payload = JSON.parse(e.data);
        if (payload.error) return;
        if (payload.heartbeat) return;

        // Backend now sends an array of ticks
        const ticks = Array.isArray(payload) ? payload : [payload];

        ticks.forEach(d => {
            // Update UI Sidebar/Prices
            const bidEl = document.getElementById(`bid-${d.symbol}`);
            const askEl = document.getElementById(`ask-${d.symbol}`);
            if (bidEl) {
                const old = parseFloat(bidEl.innerText);
                bidEl.innerText = d.bid.toFixed(5);
                bidEl.className = d.bid >= old ? 'price-up' : 'price-down';
            }
            if (askEl) askEl.innerText = d.ask.toFixed(5);

            // Update ALL charts that match this symbol
            for (let i = 1; i <= 4; i++) {
                if (window.chartSymbols[i] === d.symbol) {
                    const seriesVar = i === 1 ? window.candleSeries : window[`candleSeries${i}`];
                    if (seriesVar) {
                        const data = seriesVar.data();
                        if (data.length > 0) {
                            let lastBar = { ...data[data.length - 1] };
                            const tickPrice = d.bid;
                            lastBar.close = tickPrice;
                            lastBar.high = Math.max(lastBar.high, tickPrice);
                            lastBar.low = Math.min(lastBar.low, tickPrice);
                            seriesVar.update(lastBar);

                            // Indicators Update for this specific chart
                            if (window.indicators && window.indicators[i]) {
                                Object.keys(window.indicators[i]).forEach(key => {
                                    const [type, periodStr] = key.split('_');
                                    const period = parseInt(periodStr);
                                    if (data.length >= period) {
                                        const subset = data.slice(-period + 1);
                                        subset.push(lastBar);
                                        const lastValue = subset.reduce((a, b) => a + (b.close || b.value), 0) / period;
                                        window.indicators[i][key].update({ time: lastBar.time, value: lastValue });
                                    }
                                });
                            }
                        }
                    }
                }
            }
        });
    };

    window.tickWs.onclose = () => {
        if (window.currentSymbolsKey !== symbolsKey) return;
        console.warn(`Tick stream lost. Retrying...`);
        setTimeout(connectStream, window.reconnectDelay || 1000);
        window.reconnectDelay = Math.min((window.reconnectDelay || 1000) * 2, 30000);
    };
}
