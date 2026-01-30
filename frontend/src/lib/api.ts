import { accountState, addLog, positions, orders, chartSymbols, history } from './store';

let MasterWs: WebSocket | null = null;
let TickWs: WebSocket | null = null;
let currentTickKey = '';

export function connectMaster() {
    // In dev (port 6968 or 5173), assume backend is at 6969
    const isDev = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    const host = isDev ? 'localhost:6969' : window.location.host;
    MasterWs = new WebSocket(`ws://${host}/api/ws/master`);

    MasterWs.onopen = () => addLog("Master Stream Connected");
    MasterWs.onmessage = (e) => {
        const data = JSON.parse(e.data);
        if (data.type === 'state_update') {
            if (data.account) accountState.set(data.account);
            if (data.positions) positions.set(data.positions);
            if (data.orders) orders.set(data.orders);
        }
        if (data.type === 'log') addLog(data.message);
    };
    MasterWs.onclose = () => {
        addLog("Master Stream Lost. Reconnecting...");
        setTimeout(connectMaster, 2000);
    };
}

export function connectTicks(symbols: string[]) {
    if (symbols.length === 0) return;
    const key = symbols.sort().join(',');
    if (key === currentTickKey && TickWs?.readyState === WebSocket.OPEN) return;

    if (TickWs) {
        TickWs.close();
    }

    const isDev = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    const host = isDev ? 'localhost:6969' : window.location.host;
    currentTickKey = key;
    TickWs = new WebSocket(`ws://${host}/api/ws/ticks/${key}`);

    TickWs.onmessage = (e) => {
        const payload = JSON.parse(e.data);
        if (payload.heartbeat || payload.error) return;
        const ticks = Array.isArray(payload) ? payload : [payload];

        // Dispatch to custom event for components to listen
        window.dispatchEvent(new CustomEvent('ticks', { detail: ticks }));
    };

    TickWs.onclose = () => {
        if (currentTickKey === key) {
            setTimeout(() => connectTicks(symbols), 2000);
        }
    };
}

export async function executeTrade(payload: any) {
    const res = await fetch('/api/trade/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
    return await res.json();
}

export async function modifyTrade(ticket: number, sl: number, tp: number) {
    const res = await fetch('/api/trade/modify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticket, sl, tp })
    });
    return await res.json();
}

export async function cancelOrder(ticket: number) {
    const res = await fetch('/api/trade/cancel', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticket })
    });
    return await res.json();
}

export async function closeTrade(ticket: number) {
    const res = await fetch('/api/trade/close', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticket })
    });
    return await res.json();
}

export async function fetchHistory() {
    const res = await fetch('/api/history/deals');
    const data = await res.json();
    history.set(data);
}

export async function fetchSettings() {
    const res = await fetch('/api/settings');
    return await res.json();
}

export async function calculateLots(symbol: string, riskAmount: number, slDistance: number) {
    const res = await fetch(`/api/calculate-lots?symbol=${symbol}&risk_amount=${riskAmount}&sl_distance=${slDistance}`);
    return await res.json();
}
