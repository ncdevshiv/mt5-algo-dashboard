<script lang="ts">
  import { onMount } from "svelte";
  import Navbar from "./lib/Navbar.svelte";
  import Sidebar from "./lib/Sidebar.svelte";
  import TradePanel from "./lib/TradePanel.svelte";
  import PositionsTable from "./lib/PositionsTable.svelte";
  import ChartGrid from "./lib/ChartGrid.svelte";
  import BacktestView from "./lib/BacktestView.svelte";
  import SettingsView from "./lib/SettingsView.svelte";
  import MarketView from "./lib/MarketView.svelte";
  import { connectMaster, connectTicks } from "./lib/api";
  import { chartSymbols, currentView } from "./lib/store";

  onMount(() => {
    connectMaster();

    // Auto-connect ticks when chart symbols change
    chartSymbols.subscribe((syms) => {
      const list = Object.values(syms).filter((s) => !!s);
      connectTicks(list);
    });
  });
</script>

<div class="flex flex-col h-screen w-screen overflow-hidden">
  <Navbar />

  <div class="flex flex-1 overflow-hidden p-4 pt-0 gap-4">
    <!-- Left Sidebar -->
    <Sidebar />

    <!-- Main Workspace -->
    <main class="flex-1 flex flex-col gap-4 overflow-hidden">
      {#if $currentView === "dashboard"}
        <!-- Top Section: Charts & Order Panel -->
        <div class="flex-1 flex gap-4 min-h-0">
          <!-- Chart Area -->
          <ChartGrid />

          <!-- Right Panel: Execution -->
          <div class="w-72 flex flex-col gap-4">
            <TradePanel />
            <!-- Additional Widgets (Depth, etc) could go here -->
          </div>
        </div>

        <!-- Bottom Section: Tables -->
        <div class="h-1/3 min-h-[250px]">
          <PositionsTable />
        </div>
      {:else if $currentView === "backtest"}
        <BacktestView />
      {:else if $currentView === "settings"}
        <SettingsView />
      {:else if $currentView === "market"}
        <MarketView />
      {/if}
    </main>
  </div>
</div>
