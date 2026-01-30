<script lang="ts">
    import { onMount } from "svelte";
    import { Shield, Zap, Monitor, Server } from "lucide-svelte";

    let settings: any = null;
    let loading = true;

    onMount(async () => {
        try {
            const res = await fetch("/api/settings");
            settings = await res.json();
        } catch (e) {
            console.error(e);
        }
        loading = false;
    });
</script>

<div class="glass flex-1 flex flex-col p-6 overflow-auto">
    <div class="max-w-2xl mx-auto w-full space-y-8">
        <!-- Connection Status -->
        <div class="space-y-4">
            <h2 class="text-xl font-bold flex items-center gap-2">
                <Server size={20} class="text-blue-500" /> System Status
            </h2>
            <div
                class="bg-black/20 rounded-xl p-4 border border-white/5 grid grid-cols-2 gap-4"
            >
                <div class="space-y-1">
                    <div class="text-xs uppercase opacity-50 font-bold">
                        MT5 Connection
                    </div>
                    <div
                        class="font-bold text-lg text-green-500 flex items-center gap-2"
                    >
                        <div
                            class="w-2 h-2 rounded-full bg-green-500 animate-pulse"
                        ></div>
                        CONNECTED
                    </div>
                </div>
                <div class="space-y-1">
                    <div class="text-xs uppercase opacity-50 font-bold">
                        API Version
                    </div>
                    <div class="font-bold text-lg">
                        {#if settings}{settings.version ||
                                "1.0.0"}{:else}...{/if}
                    </div>
                </div>
                <div class="space-y-1">
                    <div class="text-xs uppercase opacity-50 font-bold">
                        Magic Number
                    </div>
                    <div class="font-bold text-lg font-mono opacity-80">
                        {#if settings}{settings.magic || "---"}{:else}...{/if}
                    </div>
                </div>
                <div class="space-y-1">
                    <div class="text-xs uppercase opacity-50 font-bold">
                        Execution Mode
                    </div>
                    <div class="font-bold text-lg opacity-80">
                        {#if settings}{settings.filling_mode ||
                                "IOC"}{:else}...{/if}
                    </div>
                </div>
            </div>
        </div>

        <!-- Trading Defaults -->
        <div class="space-y-4 opacity-50 pointer-events-none grayscale">
            <h2 class="text-xl font-bold flex items-center gap-2">
                <Zap size={20} class="text-yellow-500" /> Trading Defaults (Coming
                Soon)
            </h2>
            <div
                class="bg-black/20 rounded-xl p-6 border border-white/5 space-y-4"
            >
                <div class="flex items-center justify-between">
                    <span>Default Risk %</span>
                    <span class="font-bold">1.0%</span>
                </div>
                <div class="flex items-center justify-between">
                    <span>Default Stop Loss (Points)</span>
                    <span class="font-bold">200</span>
                </div>
            </div>
        </div>
    </div>
</div>
