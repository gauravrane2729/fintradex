import './style.css';
import { io } from 'socket.io-client';

const BACKEND_URL = 'http://localhost:5000';
const socket = io(BACKEND_URL);

// DOM Elements
const marketStatus = document.getElementById('market-status');
const topGreenName = document.getElementById('top-green-name');
const botRedName = document.getElementById('bot-red-name');
const scanCountdown = document.getElementById('scan-countdown');
const watchlistContainer = document.getElementById('watchlist-container');
const alertsContainer = document.getElementById('alerts-container');

// Socket Events
socket.on('connect', () => {
    marketStatus.className = 'status-indicator connected';
    marketStatus.textContent = 'Live';
});

socket.on('disconnect', () => {
    marketStatus.className = 'status-indicator disconnected';
    marketStatus.textContent = 'Offline';
});

socket.on('full_update', (data) => {
    updateState(data.state);
    updateWatchers(data.watchers);
    updateAlerts(data.alerts);
});

socket.on('state_update', (state) => updateState(state));
socket.on('countdown', (data) => {
    scanCountdown.textContent = `${data.next} (${data.secs}s)`;
});
socket.on('prices', (watchers) => updateWatchers(watchers));
socket.on('alerts_update', (alerts) => updateAlerts(alerts));
socket.on('alert', (newAlerts) => showToast(`${newAlerts[0]?.symbol} Triggered`));
socket.on('trade_alert', (tradeAlerts) => showToast(`Trade: ${tradeAlerts[0]?.msg}`));

function updateState(state) {
    if (!state) return;
    
    if (state.top_sectors && state.top_sectors.length > 0) {
        topGreenName.textContent = `${state.top_sectors[0].name} (${state.top_sectors[0].pct}%)`;
    }
    if (state.bot_sectors && state.bot_sectors.length > 0) {
        botRedName.textContent = `${state.bot_sectors[0].name} (${state.bot_sectors[0].pct}%)`;
    }
}

function updateWatchers(watchers) {
    if (!watchers || Object.keys(watchers).length === 0) {
        watchlistContainer.innerHTML = `<div class="empty-state">Awaiting market data...</div>`;
        return;
    }

    watchlistContainer.innerHTML = '';
    
    Object.values(watchers).forEach(w => {
        const row = document.createElement('div');
        row.className = 'stock-row';
        
        const priceClass = w.direction === 'bull' ? 'price-bull' : 'price-bear';
        let optionBadge = '';
        if (w.option && w.option.strike) {
             optionBadge = `<div class="stock-option">${w.option.strike} ${w.option.option_type}</div>`;
        }
        
        row.innerHTML = `
            <div class="stock-left">
                <div class="stock-symbol">${w.symbol}</div>
                <div class="stock-meta">
                    <span>${w.status} &middot; Lvl: ${w.level || '--'}</span>
                </div>
            </div>
            <div class="stock-right">
                <div class="stock-price ${priceClass}">₹${w.ltp || '--'}</div>
                ${optionBadge}
            </div>
        `;
        watchlistContainer.appendChild(row);
    });
}

function updateAlerts(alerts) {
    if (!alerts || alerts.length === 0) {
        alertsContainer.innerHTML = `<div class="empty-state">No signals yet...</div>`;
        return;
    }

    alertsContainer.innerHTML = '';
    alerts.forEach(a => {
        const row = document.createElement('div');
        row.className = 'alert-row';
        
        const optMsg = a.option ? `${a.option.strike} ${a.option.option_type} @ ${a.option.ltp}` : 'Awaiting option data...';
        const colorClass = a.direction === 'bull' ? 'bull' : 'bear';

        row.innerHTML = `
            <div class="alert-header">
                <div class="alert-title ${colorClass}">${a.symbol} triggered at ₹${a.ltp}</div>
                <div class="alert-time">${a.time}</div>
            </div>
            <div class="alert-desc">${optMsg}</div>
        `;
        alertsContainer.appendChild(row);
    });
}

// Toast System
let toastTimeout;
function showToast(msg) {
    let toast = document.getElementById('app-toast');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'app-toast';
        toast.className = 'toast';
        document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.classList.add('show');
    
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

const settingsOverlay = document.getElementById('settings-overlay');

document.getElementById('settings-btn').addEventListener('click', () => {
    settingsOverlay.classList.add('open');
});

document.getElementById('settings-close').addEventListener('click', () => {
    settingsOverlay.classList.remove('open');
});

document.getElementById('save-token-btn').addEventListener('click', async () => {
    const token = document.getElementById('upstox-token-input').value;
    try {
        const response = await fetch(`${BACKEND_URL}/api/settings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `token=${encodeURIComponent(token)}`
        });
        if (!response.ok) throw new Error('Network error');
        showToast('Token saved successfully');
    } catch (e) {
        showToast('Failed to save token');
    }
});

document.getElementById('clear-watchers-btn').addEventListener('click', async () => {
    try {
        await fetch(`${BACKEND_URL}/api/clear_watchers`, { method: 'POST' });
        showToast('Watchlist cleared');
        settingsOverlay.classList.remove('open');
    } catch (e) {
        showToast('Failed to clear watchlist');
    }
});

document.getElementById('reload-instruments-btn').addEventListener('click', async () => {
    try {
        await fetch(`${BACKEND_URL}/api/reload_instruments`, { method: 'POST' });
        showToast('Reloading instruments...');
        settingsOverlay.classList.remove('open');
    } catch (e) {
        showToast('Failed to reload');
    }
});
