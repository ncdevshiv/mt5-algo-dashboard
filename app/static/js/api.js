/**
 * api.js - API & Sync Helpers
 */

async function fetchSymbols() {
    try {
        const res = await fetch('/api/symbols');
        return await res.json();
    } catch (e) {
        console.error("Failed to fetch symbols", e);
        return [];
    }
}

async function fetchSettings() {
    try {
        const res = await fetch('/api/settings');
        return await res.json();
    } catch (e) {
        console.error("Failed to fetch settings", e);
        return null;
    }
}

async function fetchHistory(symbol, timeframe = 'D1') {
    try {
        const res = await fetch(`/api/history/${symbol}?timeframe=${timeframe}`);
        return await res.json();
    } catch (e) {
        console.error("Failed to load history", e);
        return null;
    }
}

// HTMX Listener for Global Sync
document.body.addEventListener('market-updated', () => {
    if (typeof htmx !== 'undefined') {
        htmx.trigger('#symbol-list', 'load');
        htmx.trigger('#market-tree-container', 'load');
    }
});
