<script lang="ts">
    export let ticket: number;
    export let currentSL: number;
    export let currentTP: number;
    export let onClose: () => void;
    export let onModify: (ticket: number, sl: number, tp: number) => Promise<void>;

    let sl = currentSL;
    let tp = currentTP;
    let saving = false;

    async function handleSave() {
        saving = true;
        try {
            await onModify(ticket, sl, tp);
            onClose();
        } catch (e) {
            console.error("Failed to save changes:", e);
        }
        saving = false;
    }
</script>

<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
    <div class="glass p-6 rounded-xl w-80">
        <div class="flex items-center justify-between mb-4">
            <h3 class="font-bold text-lg">Modify Position</h3>
            <button
                on:click={onClose}
                class="text-white/50 hover:text-white"
            >
                ✕
            </button>
        </div>

        <div class="space-y-4">
            <div class="space-y-1">
                <label class="text-xs uppercase font-bold opacity-50">Stop Loss</label>
                <input
                    type="number"
                    step="0.00001"
                    bind:value={sl}
                    class="w-full bg-black/20 rounded-lg p-2 text-red-400 focus:outline-none focus:ring-1 ring-red-500/50"
                />
            </div>

            <div class="space-y-1">
                <label class="text-xs uppercase font-bold opacity-50">Take Profit</label>
                <input
                    type="number"
                    step="0.00001"
                    bind:value={tp}
                    class="w-full bg-black/20 rounded-lg p-2 text-green-400 focus:outline-none focus:ring-1 ring-green-500/50"
                />
            </div>

            <div class="flex gap-3 mt-6">
                <button
                    on:click={onClose}
                    class="flex-1 bg-black/20 hover:bg-black/30 text-white rounded-lg py-2 text-sm font-bold transition-colors"
                >
                    Cancel
                </button>
                <button
                    on:click={handleSave}
                    disabled={saving}
                    class="flex-1 bg-blue-600 hover:bg-blue-500 text-white rounded-lg py-2 text-sm font-bold transition-colors disabled:opacity-50"
                >
                    {saving ? 'Saving...' : 'Save'}
                </button>
            </div>
        </div>
    </div>
</div>
