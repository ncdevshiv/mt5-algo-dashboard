<script lang="ts">
    import { onMount, onDestroy } from "svelte";
    import { createChart, ColorType } from "lightweight-charts";
    import { Play } from "lucide-svelte";

    let symbol = "EURUSD";
    let timeframe = "D1";
    let shortMA = 50;
    let longMA = 200;

    let loading = false;
    let results: any = null;
    let chartContainer: HTMLElement;
    let chart: any;
    let areaSeries: any;

    async function runBacktest() {
        loading = true;
        results = null; // reset
        try {
            const res = await fetch("/api/backtest/run", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    symbol,
                    timeframe,
                    strategy: "sma_crossover",
                    params: {
                        short_ma: shortMA,
                        long_ma: longMA
                    }
                })
            });

            const data = await res.json();
            results = data;

            if (results && results.equity_curve) {
                setTimeout(initChart, 100);
            }
        } catch (e) {
            console.error(e);
            alert("Error running backtest.");
        }
        loading = false;
    }

    function initChart() {
        if (!chartContainer) return;
        if (chart) chart.remove();

        chart = createChart(chartContainer, {
            layout: {
                background: { type: ColorType.Solid, color: "transparent" },
                textColor: "#6b7280",
            },
            grid: {
                vertLines: { color: "rgba(255, 255, 255, 0.05)" },
                horzLines: { color: "rgba(255, 255, 255, 0.05)" },
            },
            width: chartContainer.clientWidth,
            height: 300,
            autoSize: true,
        });

        areaSeries = chart.addAreaSeries({
            lineColor: "#2196F3",
            topColor: "rgba(33, 150, 243, 0.4)",
            bottomColor: "rgba(33, 150, 243, 0.0)",
        });

        const formattedData = results.equity_curve.map((d: any) => ({
            time: d.time.split(" ")[0], // Use only date part
            value: d.value
        }));
        areaSeries.setData(formattedData);
        chart.timeScale().fitContent();
    }
</script>

<div class="glass flex-1 flex flex-col p-6 overflow-hidden">
    <div class="flex items-end gap-4 border-b border-white/10 pb-6 mb-6">
        <div class="space-y-1">
            <label
                for="bt-symbol"
                class="text-xs uppercase font-bold opacity-50">Symbol</label
            >
            <input
                type="text"
                id="bt-symbol"
                bind:value={symbol}
                class="bg-black/20 rounded p-2 text-white font-bold block w-32 border border-white/5"
            />
        </div>
        <div class="space-y-1">
            <label
                for="bt-timeframe"
                class="text-xs uppercase font-bold opacity-50">Timeframe</label
            >
            <select
                id="bt-timeframe"
                bind:value={timeframe}
                class="bg-black/20 rounded p-2 text-white font-bold block w-32 border border-white/5"
            >
                <option value="M1">M1</option>
                <option value="M5">M5</option>
                <option value="M15">M15</option>
                <option value="M30">M30</option>
                <option value="H1">H1</option>
                <option value="H4">H4</option>
                <option value="D1">D1</option>
            </select>
        </div>
        <div class="space-y-1">
            <label
                for="bt-shortma"
                class="text-xs uppercase font-bold opacity-50">Short MA</label
            >
            <input
                type="number"
                id="bt-shortma"
                bind:value={shortMA}
                class="bg-black/20 rounded p-2 text-white font-bold block w-24 border border-white/5"
            />
        </div>
        <div class="space-y-1">
            <label
                for="bt-longma"
                class="text-xs uppercase font-bold opacity-50">Long MA</label
            >
            <input
                type="number"
                id="bt-longma"
                bind:value={longMA}
                class="bg-black/20 rounded p-2 text-white font-bold block w-24 border border-white/5"
            />
        </div>
        <button
            on:click={runBacktest}
            class="bg-blue-600 hover:bg-blue-500 text-white font-bold px-6 py-2 rounded-lg flex items-center gap-2 transition-all"
            disabled={loading}
        >
            {#if loading}
                Running...
            {:else}
                <Play size={16} /> Run Backtest
            {/if}
        </button>
    </div>

    {#if results}
        <div class="flex gap-6 min-h-0 flex-1">
            <div class="flex-1 flex flex-col gap-4">
                <div class="grid grid-cols-3 gap-4">
                    <div
                        class="bg-black/20 p-4 rounded-xl border border-white/5"
                    >
                        <div class="text-xs opacity-50 uppercase">
                            Total Return
                        </div>
                        <div
                            class="text-xl font-bold {results.total_return_pct >=
                            0
                                ? 'text-green-500'
                                : 'text-red-500'}"
                        >
                            {results.total_return_pct}%
                        </div>
                    </div>
                    <div
                        class="bg-black/20 p-4 rounded-xl border border-white/5"
                    >
                        <div class="text-xs opacity-50 uppercase">
                            Final Equity
                        </div>
                        <div class="text-xl font-bold">
                            ${results.final_equity}
                        </div>
                    </div>
                    <div
                        class="bg-black/20 p-4 rounded-xl border border-white/5"
                    >
                        <div class="text-xs opacity-50 uppercase">
                            Total Trades
                        </div>
                        <div class="text-xl font-bold">
                            {results.trades_count}
                        </div>
                    </div>
                </div>

                <div
                    class="flex-1 bg-black/20 rounded-xl border border-white/5 p-2 relative"
                >
                    <div
                        bind:this={chartContainer}
                        class="absolute inset-0"
                    ></div>
                </div>
            </div>

            <div
                class="w-80 bg-black/20 rounded-xl border border-white/5 overflow-hidden flex flex-col"
            >
                <div
                    class="p-3 border-b border-white/5 font-bold text-sm bg-white/5"
                >
                    Trade Log
                </div>
                <div class="flex-1 overflow-auto">
                    <table class="w-full text-left text-xs">
                        <thead class="text-white/40 sticky top-0 bg-[#121418]">
                            <tr>
                                <th class="p-2">Time</th>
                                <th class="p-2">Type</th>
                                <th class="p-2 text-right">PnL</th>
                            </tr>
                        </thead>
                        <tbody class="font-mono">
                            {#each results.trades as t}
                                <tr
                                    class="border-b border-white/5 hover:bg-white/5"
                                >
                                    <td class="p-2 opacity-60"
                                        >{t.entry_time.split(" ")[0]}</td
                                    >
                                    <td
                                        class="p-2 font-bold {t.type === 'LONG'
                                            ? 'text-green-500'
                                            : 'text-red-500'}">{t.type}</td
                                    >
                                    <td
                                        class="p-2 text-right {t.pnl_pct >= 0
                                            ? 'text-green-500'
                                            : 'text-red-500'}">{t.pnl_pct}%</td
                                    >
                                </tr>
                            {/each}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    {:else if !loading}
        <div
            class="flex-1 flex items-center justify-center opacity-30 font-bold text-xl"
        >
            Configure strategy and run backtest
        </div>
    {/if}
</div>
