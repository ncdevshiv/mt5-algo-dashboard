<script lang="ts">
  import { theme, accountState, currentView } from "./store";
  import {
    Sun,
    Moon,
    Activity,
    LineChart,
    FlaskConical,
    Settings,
    Store,
  } from "lucide-svelte";

  function toggleTheme() {
    theme.update((t) => {
      const next = t === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      return next;
    });
  }
</script>

<header
  class="glass flex items-center justify-between px-6 py-3 mb-4 sticky top-0 z-50"
>
  <div class="flex items-center gap-3">
    <div
      class="w-10 h-10 bg-blue-500 rounded-xl flex items-center justify-center shadow-lg shadow-blue-500/20"
    >
      <Activity class="text-white" size={24} />
    </div>
    <h1 class="text-xl font-bold tracking-tight">
      MT5<span class="text-blue-500 underline decoration-2 underline-offset-4"
        >PRIME</span
      >
    </h1>
  </div>

  <nav
    class="flex items-center gap-1 bg-black/10 p-1 rounded-xl border border-white/5"
  >
    <button
      on:click={() => currentView.set("dashboard")}
      class="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-bold transition-all {$currentView ===
      'dashboard'
        ? 'bg-white/10 text-blue-500 shadow-sm'
        : 'opacity-60 hover:opacity-100 hover:bg-white/5'}"
    >
      <LineChart size={16} /> Live Dashboard
    </button>
    <button
      on:click={() => currentView.set("backtest")}
      class="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-bold transition-all {$currentView ===
      'backtest'
        ? 'bg-white/10 text-blue-500 shadow-sm'
        : 'opacity-60 hover:opacity-100 hover:bg-white/5'}"
    >
      <FlaskConical size={16} /> Backtest Lab
    </button>
    <button
      on:click={() => currentView.set("market")}
      class="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-bold transition-all {$currentView ===
      'market'
        ? 'bg-white/10 text-blue-500 shadow-sm'
        : 'opacity-60 hover:opacity-100 hover:bg-white/5'}"
    >
      <Store size={16} /> Market Manager
    </button>
    <button
      on:click={() => currentView.set("settings")}
      class="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-bold transition-all {$currentView ===
      'settings'
        ? 'bg-white/10 text-blue-500 shadow-sm'
        : 'opacity-60 hover:opacity-100 hover:bg-white/5'}"
    >
      <Settings size={16} /> Settings
    </button>
  </nav>

  <div class="flex items-center gap-6">
    <div class="flex items-center gap-4 text-sm font-medium">
      <div class="flex flex-col items-end">
        <span class="text-xs opacity-50 uppercase tracking-widest">Equity</span>
        <span class="text-blue-500 font-bold"
          >${$accountState.equity.toLocaleString()}</span
        >
      </div>
      <div class="h-8 w-px bg-white/10"></div>
      <div class="flex flex-col items-end">
        <span class="text-xs opacity-50 uppercase tracking-widest">Balance</span
        >
        <span class="opacity-80">${$accountState.balance.toLocaleString()}</span
        >
      </div>
    </div>

    <button
      on:click={toggleTheme}
      class="p-2 rounded-full hover:bg-white/10 transition-colors"
    >
      {#if $theme === "dark"}
        <Sun size={20} class="text-yellow-500" />
      {:else}
        <Moon size={20} class="text-slate-600" />
      {/if}
    </button>
  </div>
</header>
