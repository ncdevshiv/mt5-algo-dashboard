<script lang="ts">
  import { currentSymbol } from "./store";
  import { executeTrade, calculateLots } from "./api";
  import { Shield, Zap, TrendingUp } from "lucide-svelte";

  let volume = 0.1;
  let sl = 0.0;
  let tp = 0.0;
  let riskPercent = 1.0;
  let orderType = "buy"; // buy, sell, limit...
  let oneClickEnabled = false;

  async function handleTrade(action: string) {
    if (!$currentSymbol) return;

    if (!oneClickEnabled) {
      const confirmed = confirm(
        `Confirm ${action.toUpperCase()} ${volume} lots of ${$currentSymbol}?`,
      );
      if (!confirmed) return;
    }

    // Simple visual feedback
    const btn = document.getElementById(`btn-${action}`);
    if (btn) {
      btn.style.transform = "scale(0.95)";
      setTimeout(() => (btn.style.transform = "scale(1)"), 100);
    }

    await executeTrade({
      symbol: $currentSymbol,
      action: action,
      volume: volume,
      sl: sl,
      tp: tp,
    });
  }

  async function calculatePositionSize() {
    if (!$currentSymbol || sl === 0) return;

    try {
      const result = await calculateLots($currentSymbol, riskPercent, sl);
      if (result.error) {
        console.error(result.error);
        return;
      }

      volume = result.lots;
    } catch (e) {
      console.error("Failed to calculate position size:", e);
    }
  }
</script>

<div class="glass p-4 flex flex-col gap-4">
  <div class="flex items-center justify-between pb-2 border-b border-white/10">
    <h3
      class="font-bold text-sm tracking-wide opacity-80 flex items-center gap-2"
    >
      <Zap size={16} class="text-yellow-500" /> EXECUTION
    </h3>

    <button
      class="flex items-center gap-2 text-xs font-mono {oneClickEnabled
        ? 'opacity-100 text-yellow-500'
        : 'opacity-40'}"
      on:click={() => (oneClickEnabled = !oneClickEnabled)}
    >
      <div
        class="w-6 h-3 rounded-full relative transition-colors {oneClickEnabled
          ? 'bg-yellow-500/20'
          : 'bg-white/10'}"
      >
        <div
          class="absolute top-0.5 left-0.5 w-2 h-2 rounded-full bg-current transition-transform {oneClickEnabled
            ? 'translate-x-3'
            : 'translate-x-0'}"
        ></div>
      </div>
      ONE CLICK
    </button>
  </div>

  <!-- Volume & Risk Section -->
  <div class="grid grid-cols-2 gap-3">
    <div class="space-y-1">
      <label
        for="trade-volume"
        class="text-[10px] uppercase font-bold opacity-40">Volume</label
      >
      <input
        id="trade-volume"
        type="number"
        step="0.01"
        bind:value={volume}
        class="w-full bg-black/20 rounded-lg p-2 text-center font-bold text-blue-400 focus:outline-none focus:ring-1 ring-blue-500/50"
      />
    </div>
    <div class="space-y-1">
      <label for="trade-risk" class="text-[10px] uppercase font-bold opacity-40"
        >Risk %</label
      >
      <select
        id="trade-risk"
        bind:value={riskPercent}
        class="w-full bg-black/20 rounded-lg p-2 text-center font-bold text-white/80 focus:outline-none focus:ring-1 ring-blue-500/50 appearance-none"
      >
        <option value={0.1}>0.1%</option>
        <option value={0.25}>0.25%</option>
        <option value={0.5}>0.5%</option>
        <option value={1.0}>1.0%</option>
        <option value={2.0}>2.0%</option>
        <option value={5.0}>5.0%</option>
      </select>
    </div>
  </div>

  <!-- SL/TP Section -->
  <div class="grid grid-cols-2 gap-3">
    <div class="space-y-1 relative group">
      <label
        class="text-[10px] uppercase font-bold opacity-40 flex items-center gap-1"
      >
        <Shield size={10} /> Stop Loss
      </label>
      <input
        type="number"
        step="0.00001"
        bind:value={sl}
        on:change={calculatePositionSize}
        placeholder="0.00000"
        class="w-full bg-black/20 rounded-lg p-2 text-sm text-red-400 focus:outline-none focus:ring-1 ring-red-500/50"
      />
    </div>
    <div class="space-y-1">
      <label
        class="text-[10px] uppercase font-bold opacity-40 flex items-center gap-1"
      >
        <TrendingUp size={10} /> Take Profit
      </label>
      <input
        type="number"
        step="0.00001"
        bind:value={tp}
        placeholder="0.00000"
        class="w-full bg-black/20 rounded-lg p-2 text-sm text-green-400 focus:outline-none focus:ring-1 ring-green-500/50"
      />
    </div>
  </div>

  <!-- Action Buttons -->
  <div class="grid grid-cols-2 gap-3 mt-2">
    <button
      id="btn-sell"
      on:click={() => handleTrade("sell")}
      class="bg-red-500/10 hover:bg-red-500/20 text-red-500 border border-red-500/20 rounded-xl py-3 font-bold transition-all hover:scale-[1.02] active:scale-95 flex flex-col items-center"
    >
      <span class="text-lg">SELL</span>
    </button>
    <button
      id="btn-buy"
      on:click={() => handleTrade("buy")}
      class="bg-green-500/10 hover:bg-green-500/20 text-green-500 border border-green-500/20 rounded-xl py-3 font-bold transition-all hover:scale-[1.02] active:scale-95 flex flex-col items-center"
    >
      <span class="text-lg">BUY</span>
    </button>
  </div>
</div>
