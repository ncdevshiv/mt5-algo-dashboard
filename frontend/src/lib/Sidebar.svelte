<script lang="ts">
  import { onMount } from "svelte";
  import { currentSymbol, addLog } from "./store";
  import { Search, TrendingUp, TrendingDown } from "lucide-svelte";

  let symbols: any[] = [];
  let ticks: Record<string, any> = {};

  async function fetchSymbols() {
    const res = await fetch("/api/symbols");
    try {
      symbols = await res.json();
      console.log("Fetched symbols:", symbols);
      if (symbols.length > 0 && !$currentSymbol) {
        currentSymbol.set(symbols[0].name);
      }
    } catch (e) {
      console.error("Failed to parse symbols:", e);
    }
  }

  onMount(() => {
    fetchSymbols();
    window.addEventListener("ticks", ((e: CustomEvent) => {
      const newTicks = e.detail;
      newTicks.forEach((t: any) => {
        ticks[t.symbol] = t;
      });
      ticks = { ...ticks }; // trigger reactivity
    }) as any);
  });

  function selectSymbol(s: string) {
    currentSymbol.set(s);
  }
</script>

<aside class="glass w-72 flex flex-col h-full overflow-hidden">
  <div class="p-4 border-b border-white/10">
    <div class="relative group">
      <Search
        class="absolute left-3 top-1/2 -translate-y-1/2 opacity-30 group-focus-within:opacity-100 transition-opacity"
        size={16}
      />
      <input
        type="text"
        placeholder="Search Market..."
        class="w-full bg-black/20 rounded-lg py-2 pl-10 pr-4 text-sm focus:outline-none focus:ring-1 ring-blue-500/50"
      />
    </div>
  </div>

  <div class="flex-1 overflow-y-auto p-2 space-y-1">
    {#each symbols as s}
      <button
        on:click={() => selectSymbol(s.name)}
        class="w-full text-left p-3 rounded-xl transition-all hover:bg-white/5 group border border-transparent hover:border-white/5 {$currentSymbol ===
        s.name
          ? 'bg-blue-500/10 border-blue-500/20 shadow-inner'
          : ''}"
      >
        <div class="flex justify-between items-center">
          <span
            class="font-bold tracking-tight {$currentSymbol === s.name
              ? 'text-blue-500'
              : 'opacity-80'}">{s.name}</span
          >
          {#if ticks[s.name]}
            <span
              class="text-xs font-mono {ticks[s.name].bid >=
              (ticks[s.name].last || 0)
                ? 'text-green-500'
                : 'text-red-500'}"
            >
              {ticks[s.name].bid.toFixed(5)}
            </span>
          {/if}
        </div>
        <div class="flex justify-between items-center mt-1">
          <span
            class="text-[10px] opacity-30 uppercase tracking-widest font-bold"
            >Forex Major</span
          >
          {#if ticks[s.name]}
            <div class="flex items-center gap-1">
              {#if ticks[s.name].bid >= (ticks[s.name].last || 0)}
                <TrendingUp size={10} class="text-green-500" />
              {:else}
                <TrendingDown size={10} class="text-red-500" />
              {/if}
              <span class="text-[10px] opacity-40"
                >Spread: {(
                  (ticks[s.name].ask - ticks[s.name].bid) *
                  10000
                ).toFixed(1)}</span
              >
            </div>
          {/if}
        </div>
      </button>
    {/each}
  </div>

  {#if symbols.length === 0}
    <div class="p-4 text-center opacity-40 text-xs mt-auto pb-8">
      <p class="mb-2">No symbols found</p>
      <button
        class="bg-white/10 px-3 py-1 rounded hover:bg-white/20 transition-colors"
        on:click={fetchSymbols}
      >
        Retry Connection
      </button>
    </div>
  {/if}
</aside>
