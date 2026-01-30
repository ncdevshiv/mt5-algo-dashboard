/**
 * trade.js - Trading & UI Updates
 */

function updateAccountUI(acc) {
    const fields = ['balance', 'equity', 'margin', 'free_margin'];
    fields.forEach(f => {
        const el = document.getElementById(`stat-${f}`);
        if (el && acc[f] !== undefined) {
            el.innerText = acc[f].toFixed(2);
            if (f === 'equity') {
                el.parentElement.style.boxShadow = '0 0 10px var(--accent-glow)';
                setTimeout(() => el.parentElement.style.boxShadow = 'none', 500);
            }
        }
    });
}

function updatePositionsUI(positions) {
    const tbody = document.getElementById('positions-body');
    if (!tbody || !positions) return;

    if (positions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center">No open positions</td></tr>';
        return;
    }

    let html = '';
    positions.forEach(p => {
        const typeClass = p.type === 0 ? 'badge-buy' : 'badge-sell';
        const typeLabel = p.type === 0 ? 'BUY' : 'SELL';
        html += `
            <tr>
                <td>${p.ticket}</td>
                <td>${p.symbol}</td>
                <td><span class="badge ${typeClass}">${typeLabel}</span></td>
                <td>${p.volume}</td>
                <td class="${p.profit >= 0 ? 'price-up' : 'price-down'}">${p.profit.toFixed(2)}</td>
                <td>
                    <button class="btn-sm btn-danger" hx-post="/api/trade/close" hx-vals='{"ticket": ${p.ticket}}' hx-swap="none">Close</button>
                </td>
            </tr>
        `;
    });
    tbody.innerHTML = html;
    if (typeof htmx !== 'undefined') htmx.process(tbody);
}

function updateOrdersUI(orders) {
    const tbody = document.getElementById('orders-body');
    if (!tbody || !orders) return;

    if (orders.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center">No pending orders</td></tr>';
        return;
    }

    let html = '';
    orders.forEach(o => {
        html += `
            <tr>
                <td>${o.ticket}</td>
                <td>${o.symbol}</td>
                <td>${o.volume}</td>
                <td>${o.price_open}</td>
                <td><button class="btn-sm btn-danger" hx-post="/api/trade/cancel" hx-vals='{"ticket": ${o.ticket}}' hx-swap="none">Cancel</button></td>
            </tr>
        `;
    });
    tbody.innerHTML = html;
    if (typeof htmx !== 'undefined') htmx.process(tbody);
}

async function calculateRisk() {
    const riskPercent = parseFloat(document.getElementById('risk-percent').value);
    const balance = (window.accountState && window.accountState.balance) || 0;

    if (balance === 0) {
        if (typeof log === 'function') log("Cannot calculate: Balance unknown", "error");
        return;
    }

    const riskAmount = (balance * riskPercent) / 100;
    const slPrice = parseFloat(document.getElementById('order-sl').value);
    const currentPrice = parseFloat(document.getElementById(`bid-${window.currentSymbol}`)?.innerText || 0);

    if (slPrice === 0 || currentPrice === 0) {
        if (typeof log === 'function') log("Set Stop Loss (SL) to use Risk Calc", "error");
        return;
    }

    const slDistance = Math.abs(currentPrice - slPrice);

    try {
        const res = await fetch(`/api/calculate-lots?symbol=${window.currentSymbol}&risk_amount=${riskAmount}&sl_distance=${slDistance}`);
        const data = await res.json();

        if (data.error) {
            if (typeof log === 'function') log(`Risk Engine Error: ${data.error}`, "error");
            return;
        }

        document.getElementById('order-volume').value = data.lots;
        if (typeof log === 'function') {
            log(`STRICT RISK: ${data.lots} Lots ($${riskAmount.toFixed(2)} @ ${data.symbol})`, "success");
        }
    } catch (e) {
        console.error("Risk calculation failed", e);
    }
}

function toggleOneClick(input) {
    const isEnabled = input.checked;
    if (typeof log === 'function') {
        log(`One-Click Trading: ${isEnabled ? 'ENABLED' : 'DISABLED'}`, isEnabled ? 'success' : 'info');
    }
    // No confirmation bypass needed as we don't have a confirmation modal yet,
    // but this sets the stage for instant execution enhancements.
}

document.body.addEventListener('htmx:afterRequest', (evt) => {
    if (evt.detail.target.id === 'trade-response') {
        const data = JSON.parse(evt.detail.xhr.responseText);
        if (data.status === 'success') {
            if (typeof showToast === 'function') showToast(`Order Executed: ${data.ticket}`, 'success');
        } else {
            if (typeof showToast === 'function') showToast(`Order Failed: ${data.message}`, 'danger');
        }
    }
});

function toggleOrderPrice(select) {
    const group = document.getElementById('entry-price-group');
    if (group) group.style.display = select.value.includes('limit') ? 'block' : 'none';
}

function openModifyModal(ticket, sl, tp) {
    document.getElementById('m-ticket').value = ticket;
    document.getElementById('m-ticket-display').innerText = ticket;
    document.getElementById('m-sl').value = sl;
    document.getElementById('m-tp').value = tp;
    document.getElementById('modifyModal').style.display = 'flex';
}

function closeModifyModal() {
    document.getElementById('modifyModal').style.display = 'none';
}
