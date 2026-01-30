<script lang="ts">
    import { Folder, Check, ChevronRight, ChevronDown } from "lucide-svelte";

    export let name: string;
    export let content: any; // Can be a folder (dict) or a symbol (dict with type='symbol')

    let expanded = false;

    async function toggleSymbol(symbol: string, currentStatus: boolean) {
        try {
            await fetch("/api/market/toggle", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ symbol, enabled: !currentStatus }),
            });
            // Optimistic update
            content.visible = !currentStatus;
            // In a real app we might want to dispatch an event to refresh the tree from parent
        } catch (e) {
            console.error(e);
        }
    }

    function isFolder(node: any) {
        return !node.type || node.type !== "symbol";
    }
</script>

{#if !name.startsWith("_")}
    {#if isFolder(content)}
        <div class="ml-4 border-l border-white/5 pl-2">
            <button
                on:click={() => (expanded = !expanded)}
                class="flex items-center gap-2 py-1 px-2 w-full hover:bg-white/5 rounded text-left opacity-80 hover:opacity-100 transition-colors"
            >
                {#if expanded}
                    <ChevronDown size={14} />
                    <Folder size={14} class="text-blue-400" />
                {:else}
                    <ChevronRight size={14} />
                    <Folder size={14} class="text-white/40" />
                {/if}
                <span class="font-bold text-sm select-none">{name}</span>
            </button>

            {#if expanded}
                <div class="mt-1 space-y-1">
                    {#each Object.entries(content) as [key, val]}
                        <svelte:self name={key} content={val} />
                    {/each}
                </div>
            {/if}
        </div>
    {:else}
        <!-- It is a symbol -->
        <div
            class="ml-8 flex items-center justify-between py-2 px-3 bg-white/5 border border-white/5 rounded-lg group hover:bg-white/10 transition-colors mb-1"
        >
            <div>
                <div class="font-bold text-sm tracking-tight">{name}</div>
                <div class="text-[10px] opacity-40">
                    {content.description || ""}
                </div>
            </div>
            <button
                on:click={() => toggleSymbol(name, content.visible)}
                class="w-6 h-6 rounded flex items-center justify-center transition-colors {content.visible
                    ? 'bg-green-500/20 text-green-500'
                    : 'bg-white/5 opacity-30 hover:opacity-100'}"
            >
                <Check
                    size={12}
                    class={content.visible ? "opacity-100" : "opacity-0"}
                />
            </button>
        </div>
    {/if}
{/if}
