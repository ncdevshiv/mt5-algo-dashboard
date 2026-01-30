import { writable } from 'svelte/store';

export const theme = writable('dark');
export const currentView = writable<'dashboard' | 'backtest' | 'settings' | 'market'>('dashboard');
export const currentSymbol = writable('');
export const chartSymbols = writable<Record<number, string>>({ 1: '', 2: '', 3: '', 4: '' });
export const accountState = writable({ balance: 0, equity: 0, margin: 0, free_margin: 0 });
export const logs = writable<string[]>([]);
export const positions = writable<any[]>([]);
export const orders = writable<any[]>([]);
export const history = writable<any[]>([]);

export function addLog(msg: string) {
    logs.update(l => [`[${new Date().toLocaleTimeString()}] ${msg}`, ...l.slice(0, 99)]);
}
