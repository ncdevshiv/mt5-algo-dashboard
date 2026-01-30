<script lang="ts">
    import { onMount } from "svelte";
    import { Search, Folder, Check, Loader2 } from "lucide-svelte";
    import TreeItem from "./TreeItem.svelte";

    let tree: any = null;
    let loading = true;
    let searchQuery = "";
    let searchResults: any[] = [];
    let isSearching = false;

    async function fetchTree() {
        loading = true;
        try {
            const res = await fetch("/api/market/tree");
            tree = await res.json();
        } catch (e) {
            console.error(e);
        }
        loading = false;
    }

    async function handleSearch() {
        if (searchQuery.length < 2) {
            isSearching = false;
            searchResults = [];
            return;
        }
        isSearching = true;
        const res = await fetch(`/api/market/search?q=${searchQuery}`);
        searchResults = await res.json();
    }

    async function toggleSymbol(symbol: string, currentStatus: boolean) {
        // Optimistic updatte
        // In a real tree, we'd need to find the node.
        // For search results it's easy.
        if (isSearching) {
            searchResults = searchResults.map((s) =>
                s.name === symbol ? { ...s, visible: !currentStatus } : s,
            );
        }

        try {
            await fetch("/api/market/toggle", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ symbol, enabled: !currentStatus }),
            });
            if (!isSearching) fetchTree(); // Refresh tree if not searching
        } catch (e) {
            console.error(e);
        }
    }

    onMount(fetchTree);
</script>

<div class="glass flex-1 flex flex-col overflow-hidden">
    <!-- Header -->
    <div class="p-4 border-b border-white/10 flex items-center justify-between">
        <h2 class="font-bold text-lg flex items-center gap-2">
            <Folder size={20} class="text-blue-500" /> Market Manager
        </h2>
        <div class="relative w-64">
            <Search
                class="absolute left-3 top-1/2 -translate-y-1/2 opacity-30"
                size={16}
            />
            <input
                type="text"
                bind:value={searchQuery}
                on:input={handleSearch}
                placeholder="Search symbols..."
                class="w-full bg-black/20 rounded-lg py-2 pl-10 pr-4 text-sm focus:outline-none focus:ring-1 ring-blue-500/50"
            />
        </div>
    </div>

    <!-- Content -->
    <div class="flex-1 overflow-auto p-4">
        {#if loading}
            <div class="flex items-center justify-center h-full opacity-50">
                <Loader2 class="animate-spin" />
            </div>
        {:else if isSearching}
            <!-- Search Results -->
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {#each searchResults as s}
                    <div
                        class="bg-white/5 border border-white/5 rounded-xl p-3 flex items-center justify-between group hover:bg-white/10 transition-colors"
                    >
                        <div>
                            <div class="font-bold">{s.name}</div>
                            <div class="text-xs opacity-50">
                                {s.description}
                            </div>
                        </div>
                        <button
                            on:click={() => toggleSymbol(s.name, s.visible)}
                            class="w-8 h-8 rounded-lg flex items-center justify-center transition-colors {s.visible
                                ? 'bg-green-500/20 text-green-500'
                                : 'bg-white/5 opacity-50 hover:opacity-100 hover:bg-white/10'}"
                        >
                            <Check
                                size={16}
                                class={s.visible ? "opacity-100" : "opacity-0"}
                            />
                        </button>
                    </div>
                {/each}
                {#if searchResults.length === 0}
                    <div class="col-span-full text-center opacity-30 py-10">
                        No matches found
                    </div>
                {/if}
            </div>
        {:else if tree}
            <!-- Tree View (Simplified recursive rendering handled by flattening or just iterating categories for MVP) -->
            <!-- Since tree structure is dynamic deep nesting, iterating top level categories is safer for MVP -->
            <div class="space-y-6">
                {#each Object.entries(tree) as [category, content]}
                    {#if !category.startsWith("_")}
                        <div class="space-y-2">
                            <!-- Top Level Categories -->
                            <TreeItem name={category} {content} />
                        </div>
                    {/if}
                {/each}
            </div>
        {/if}
    </div>
</div>
