<script lang="ts">
  import { positions, orders, history } from "./store";
  import { XCircle, Edit2, History, Clock } from "lucide-svelte";
  import OrderModify from "./OrderModify.svelte";
  import { fetchHistory, modifyTrade, cancelOrder, closeTrade } from "./api";

  let activeTab: "positions" | "orders" | "history" = "positions";
  let editingTicket: number | null = null;
  let editSL = 0;
  let editTP = 0;

  function switchTab(tab: "positions" | "orders" | "history") {
    activeTab = tab;
    if (tab === "history") fetchHistory();
  }

  function startEdit(p: any) {
    editingTicket = p.ticket;
    editSL = p.sl;
    editTP = p.tp;
  }

  async function handleModify(ticket: number, sl: number, tp: number) {
    try {
      await modifyTrade(ticket, sl, tp);
      editingTicket = null;
    } catch (e) {
      console.error("Failed to modify position:", e);
    }
  }

  async function handleCancel(ticket: number) {
    try {
      await cancelOrder(ticket);
    } catch (e) {
      console.error("Failed to cancel order:", e);
    }
  }

  async function handleClose(ticket: number) {
    try {
      await closeTrade(ticket);
    } catch (e) {
      console.error("Failed to close position:", e);
    }
  }

  // Helper to get profit color
  const pColor = (v: number) =>
    v > 0 ? "text-green-500" : v < 0 ? "text-red-500" : "text-gray-400";
</script>

<div class="glass flex-1 flex flex-col overflow-hidden min-h-[250px]">
  <div
    class="flex items-center gap-6 px-4 py-2 border-b border-white/10 bg-black/10"
  >
    <button
      on:click={() => switchTab("positions")}
      class="text-sm font-bold pb-2 -mb-2.5 transition-colors {activeTab ===
      'positions'
        ? 'text-blue-500 border-b-2 border-blue-500'
        : 'opacity-50 hover:opacity-100'}"
    >
      Positions ({ $positions.length })
    </button>
    <button
      on:click={() => switchTab("orders")}
      class="text-sm font-bold pb-2 -mb-2.5 transition-colors {activeTab ===
      'orders'
        ? 'text-blue-500 border-b-2 border-blue-500'
        : 'opacity-50 hover:opacity-100'}"
    >
      Orders ({ $orders.length })
    </button>
    <button
      on:click={() => switchTab("history")}
      class="text-sm font-bold pb-2 -mb-2.5 transition-colors {activeTab ===
      'history'
        ? 'text-blue-500 border-b-2 border-blue-500'
        : 'opacity-50 hover:opacity-100'}"
    >
      History
    </button>
  </div>

  <div class="flex-1 overflow-auto">
    <table class="w-full text-left border-collapse">
      <thead
        class="sticky top-0 bg-black/20 backdrop-blur z-10 text-[10px] uppercase font-bold text-white/40"
      >
        <tr>
          {#if activeTab === "positions"}
            <th class="p-3">Ticket</th>
            <th class="p-3">Symbol</th>
            <th class="p-3">Type</th>
            <th class="p-3">Vol</th>
            <th class="p-3">Price</th>
            <th class="p-3">S/L</th>
            <th class="p-3">T/P</th>
            <th class="p-3">Profit</th>
            <th class="p-3 text-right">Action</th>
          {:else if activeTab === "orders"}
            <th class="p-3">Ticket</th>
            <th class="p-3">Symbol</th>
            <th class="p-3">Type</th>
            <th class="p-3">Vol</th>
            <th class="p-3">Open Price</th>
            <th class="p-3 text-right">Action</th>
          {:else}
            <th class="p-3">Time</th>
            <th class="p-3">Symbol</th>
            <th class="p-3">Type</th>
            <th class="p-3">Vol</th>
            <th class="p-3">Price</th>
            <th class="p-3">Profit</th>
            <th class="p-3">Comment</th>
          {/if}
        </tr>
      </thead>
      <tbody class="text-xs font-mono divide-y divide-white/5">
        {#if activeTab === "positions"}
          {#if $positions.length === 0}
            <tr
              ><td colspan="9" class="p-8 text-center opacity-30 italic"
                >No open positions</td
              ></tr
            >
          {:else}
            {#each $positions as p}
              <tr class="hover:bg-white/5 transition-colors group">
                <td class="p-3 opacity-60">#{p.ticket}</td>
                <td class="p-3 font-bold">{p.symbol}</td>
                <td class="p-3">
                  <span
                    class="px-1.5 py-0.5 rounded {p.type === 0
                      ? 'bg-green-500/20 text-green-500'
                      : 'bg-red-500/20 text-red-500'} font-bold text-[10px]"
                  >
                    {p.type === 0 ? "BUY" : "SELL"}
                  </span>
                </td>
                <td class="p-3 font-bold">{p.volume.toFixed(2)}</td>
                <td class="p-3">{p.price_open.toFixed(5)}</td>
                <td class="p-3 text-red-400">{p.sl.toFixed(5)}</td>
                <td class="p-3 text-green-400">{p.tp.toFixed(5)}</td>
                <td class="p-3 font-bold {pColor(p.profit)}"
                  >${p.profit.toFixed(2)}</td
                >
                <td
                  class="p-3 text-right flex justify-end gap-1 opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  <button
                    on:click={() => startEdit(p)}
                    class="text-blue-400 hover:bg-blue-500/10 p-1.5 rounded transition-all"
                    title="Modify"><Edit2 size={14} /></button
                  >
                  <button
                    on:click={() => handleClose(p.ticket)}
                    class="text-red-500 hover:bg-red-500/10 p-1.5 rounded transition-all"
                    ><XCircle size={14} /></button
                  >
                </td>
              </tr>
            {/each}
          {/if}
        {:else if activeTab === "orders"}
          {#if $orders.length === 0}
            <tr
              ><td colspan="6" class="p-8 text-center opacity-30 italic"
                >No pending orders</td
              ></tr
            >
          {:else}
            {#each $orders as o}
              <tr class="hover:bg-white/5 transition-colors">
                <td class="p-3 opacity-60">#{o.ticket}</td>
                <td class="p-3 font-bold">{o.symbol}</td>
                <td
                  class="p-3 text-[10px] opacity-70 {o.type % 2 === 0
                    ? 'text-green-400'
                    : 'text-red-400'}">{o.type_str || "LIMIT"}</td
                >
                <td class="p-3">{o.volume.toFixed(2)}</td>
                <td class="p-3">{o.price_open.toFixed(5)}</td>
                <td class="p-3 text-right"
                  ><button on:click={() => handleCancel(o.ticket)} class="text-red-500 hover:bg-red-500/10 p-1 rounded"
                    ><XCircle size={14} /></button
                  ></td
                >
              </tr>
            {/each}
          {/if}
        {:else}
          {#each $history as h}
            <tr class="hover:bg-white/5 transition-colors">
              <td class="p-3 opacity-50"
                >{new Date(h.time * 1000).toLocaleString()}</td
              >
              <td class="p-3 font-bold">{h.symbol}</td>
              <td class="p-3"
                ><span
                  class="{h.type === 0
                    ? 'text-green-500'
                    : 'text-red-500'} text-[10px]"
                  >{h.type === 0 ? "BUY" : "SELL"}</span
                ></td
              >
              <td class="p-3">{h.volume.toFixed(2)}</td>
              <td class="p-3">{h.price.toFixed(5)}</td>
              <td class="p-3 font-bold {pColor(h.profit)}"
                >${h.profit.toFixed(2)}</td
              >
              <td class="p-3 opacity-50 text-[10px]">{h.comment}</td>
            </tr>
          {/each}
        {/if}
      </tbody>
    </table>
  </div>

  {#if editingTicket}
    <OrderModify
      ticket={editingTicket}
      currentSL={editSL}
      currentTP={editTP}
      onClose={() => (editingTicket = null)}
      onModify={handleModify}
    />
  {/if}
</div>
