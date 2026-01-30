<script lang="ts">
  import { onMount, onDestroy } from "svelte";
  import { createChart, ColorType } from "lightweight-charts";
  import { currentSymbol, chartSymbols } from "./store";
  import { LineChart } from "lucide-svelte";

  export let id: number;
  let chartContainer: HTMLElement;
  let chart: any;
  let candleSeries: any;
  let indicators: Record<string, any> = {};
  let chartData: any[] = [];
  let timeframe = "D1";

  // --- Data Fetching ---
  async function fetchChartData(symbol: string) {
    if (!symbol) return;

    try {
      const res = await fetch(`/api/history/${symbol}?timeframe=${timeframe}&n=500`);
      const data = await res.json();

      if (data.error) {
        console.error(data.error);
        return;
      }

      chartData = data.map((d: any) => ({
        time: d.time.split(" ")[0], // Use only date part for daily timeframe
        open: d.open,
        high: d.high,
        low: d.low,
        close: d.close,
      }));

      if (candleSeries) {
        candleSeries.setData(chartData);
        chart.timeScale().fitContent();
      }
    } catch (e) {
      console.error("Failed to fetch chart data:", e);
    }
  }

  // --- Indicator Logic ---
  function calculateMA(data: any[], period: number) {
    let result = [];
    for (let i = 0; i < data.length; i++) {
      if (i < period - 1) {
        result.push({ time: data[i].time, value: NaN });
        continue;
      }
      let sum = 0;
      for (let j = 0; j < period; j++) {
        sum += data[i - j].close;
      }
      result.push({ time: data[i].time, value: sum / period });
    }
    return result.filter((d) => !isNaN(d.value));
  }

  function toggleIndicator(type: "SMA" | "EMA" | "RSI", period: number) {
    const key = `${type}${period}`;
    if (indicators[key]) {
      // Remove
      chart.removeSeries(indicators[key]);
      delete indicators[key];
    } else {
      // Add
      if (chartData.length === 0) return;

      const lineSeries = chart.addLineSeries({
        color: type === "SMA" ? "#2196F3" : "#FF9800",
        lineWidth: 2,
        title: key,
      });

      const data = calculateMA(chartData, period);
      lineSeries.setData(data);
      indicators[key] = lineSeries;
    }
  }

  // Sync this chart's symbol with global store for ID 1 (Primary)
  $: if (id === 1 && $currentSymbol) {
    chartSymbols.update((s) => ({ ...s, [id]: $currentSymbol }));
    fetchChartData($currentSymbol);
  }

  onMount(() => {
    chart = createChart(chartContainer, {
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#6b7280",
        fontFamily: "'Outfit', sans-serif",
      },
      grid: {
        vertLines: { color: "rgba(255, 255, 255, 0.05)" },
        horzLines: { color: "rgba(255, 255, 255, 0.05)" },
      },
      width: chartContainer.clientWidth,
      height: chartContainer.clientHeight,
      autoSize: true, // Handle resizing automatically
    });

    candleSeries = chart.addCandlestickSeries({
      upColor: "#34c759",
      downColor: "#ff3b30",
      borderVisible: false,
      wickUpColor: "#34c759",
      wickDownColor: "#ff3b30",
    });

    // Initial Fit
    chart.timeScale().fitContent();

    window.addEventListener("ticks", ((e: CustomEvent) => {
      const ticks = e.detail;
      const mySymbol = $chartSymbols[id] || $currentSymbol;

      // Find latest tick for this chart's symbol
      const latestInfo = ticks.find((t: any) => t.symbol === mySymbol);

      if (latestInfo && candleSeries && chartData.length > 0) {
        // Update the current candle with latest tick data
        const lastBar = chartData[chartData.length - 1];
        const newBar = {
          ...lastBar,
          close: latestInfo.bid,
          high: Math.max(lastBar.high, latestInfo.bid),
          low: Math.min(lastBar.low, latestInfo.bid),
        };
        chartData[chartData.length - 1] = newBar;
        candleSeries.setData(chartData);
      }
    }) as any);
  });

  onDestroy(() => {
    if (chart) chart.remove();
  });
</script>

<div class="glass w-full h-full relative p-1 overflow-hidden group">
  <div class="absolute top-3 left-3 z-10 flex gap-2">
    <div
      class="px-2 py-1 rounded bg-black/40 backdrop-blur text-xs font-bold text-blue-500 border border-white/5"
    >
      {$currentSymbol || "SELECT ASSET"}
    </div>
    <div
      class="px-2 py-1 rounded bg-black/40 backdrop-blur text-xs text-white/50 border border-white/5"
    >
      {timeframe}
    </div>
  </div>

  <div
    class="absolute top-3 right-3 z-10 opacity-0 group-hover:opacity-100 transition-opacity flex gap-1"
  >
    <button
      on:click={() => toggleIndicator("SMA", 20)}
      class="px-2 py-1 rounded bg-white/10 text-[10px] font-bold hover:bg-white/20"
      >SMA 20</button
    >
    <button
      on:click={() => toggleIndicator("EMA", 50)}
      class="px-2 py-1 rounded bg-white/10 text-[10px] font-bold hover:bg-white/20"
      >EMA 50</button
    >
  </div>

  <div bind:this={chartContainer} class="w-full h-full"></div>
</div>
