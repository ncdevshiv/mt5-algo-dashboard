<script lang="ts">
  import { onMount } from 'svelte';
  import { Maximize2, Grid, LayoutGrid } from 'lucide-svelte';
  import Chart from './Chart.svelte';
  
  // Layout State
  let layout: 'single' | 'split' | 'quad' = 'single';
  
  // Active chart check
  const activeCharts = {
    single: [1],
    split: [1, 2],
    quad: [1, 2, 3, 4]
  };

  function setLayout(l: 'single' | 'split' | 'quad') {
    layout = l;
    // Dispatch resize event after DOM update
    setTimeout(() => window.dispatchEvent(new Event('resize')), 100);
  }
</script>

<div class="glass flex-1 flex flex-col overflow-hidden relative group">
  <!-- Layout Controls (Floating) -->
  <div class="absolute top-2 right-2 z-50 flex gap-1 bg-black/40 backdrop-blur rounded p-1 border border-white/10 opacity-0 group-hover:opacity-100 transition-opacity">
    <button 
      on:click={() => setLayout('single')}
      class="p-1 rounded hover:bg-white/10 {layout === 'single' ? 'text-blue-500' : 'text-white/50'}"
      title="Single View"
    >
      <Maximize2 size={14} />
    </button>
    <button 
      on:click={() => setLayout('split')}
      class="p-1 rounded hover:bg-white/10 {layout === 'split' ? 'text-blue-500' : 'text-white/50'}"
      title="Split View"
    >
      <LayoutGrid size={14} />
    </button>
    <button 
      on:click={() => setLayout('quad')}
      class="p-1 rounded hover:bg-white/10 {layout === 'quad' ? 'text-blue-500' : 'text-white/50'}"
      title="Quad View"
    >
      <Grid size={14} />
    </button>
  </div>

  <!-- Grid Container -->
  {#if layout === 'single'}
    <div class="w-full h-full p-1">
        <Chart id={1} />
    </div>
  {:else if layout === 'split'}
    <div class="w-full h-full grid grid-cols-2 gap-1 p-1">
        <Chart id={1} />
        <Chart id={2} />
    </div>
  {:else}
    <div class="w-full h-full grid grid-cols-2 grid-rows-2 gap-1 p-1">
        <Chart id={1} />
        <Chart id={2} />
        <Chart id={3} />
        <Chart id={4} />
    </div>
  {/if}
</div>
