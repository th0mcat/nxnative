// The oldest SDKs (Cars 3: Driven to Win, SDK 0) build nn::os's address space allocators in nnosInitialize from constants, the 36-bit process's layout: ASLR region
// [0x8000000, +64 GB), stack region [0x8000000, +2 GB). Later SDKs ask svcGetInfo. The host's regions are elsewhere, so every MapMemory of a thread's stack landed outside the stack
// region (0xdc01) and CreateThread aborted. The constructor is given the host's regions for exactly those two constants and passes anything else through.
#include "hle.h"

void dm_guest_regions(uint64_t *as, uint64_t *as_n, uint64_t *stack, uint64_t *stack_n);

HLE_FORCE_DIRECT("_ZN2nn2os6detail21AddressSpaceAllocatorC1Emmm", "SDK 0 hardcodes the 36-bit layout's regions; the host's guest regions replace them (hle_oldlayout.c)", void, h_as_alloc_ctor, void *self, uint64_t base, uint64_t size, uint64_t guard) {
    static void (*orig)(void *, uint64_t, uint64_t, uint64_t);
    if (!orig) orig = guest_sym("_ZN2nn2os6detail21AddressSpaceAllocatorC2Emmm");
    if (base == 0x8000000 && (size == 0x1000000000ull || size == 0x80000000ull)) {
        uint64_t as, as_n, stack, stack_n;
        dm_guest_regions(&as, &as_n, &stack, &stack_n);
        if (size == 0x80000000ull) base = stack, size = stack_n; else base = as, size = as_n;
        LOG("old SDK address space layout: allocator over %#llx +%#llx", (unsigned long long)base, (unsigned long long)size);
    }
    orig(self, base, size, guard);
}
