# Cars 3: Driven to Win (`01008D1001512000`)

SDK 0 (`nnSdk-0_12_17`, the module carries no version string the host can read), NVN. Modules `main`, `subsdk0` (nn::sf), `subsdk1` (NintendoSDK_NVN), `subsdk2` (NintendoSDK_libcurl) and `sdk`. Played on a Mac app with a GameSir G8 controller: the intro, the intro level and the first level, with no crash.

The game's profile (`game.tsv`) and shader tables are not in this folder yet: they come from the user's own extraction and the build writes a provisional profile, so `mem_reserve` and `app_pool` are still the survey's guesses.

## Issues found on SDK 0

- **Abort in `ThreadManager::CreateThread`.** `nn::os` initialisation hardcodes a 36-bit layout: `AddressSpaceAllocator(0x8000000, 0x1000000000, 0x4000)` for the ASLR region and `(0x8000000, 0x80000000, 0x4000)` for the stack region, and never calls `GetInfo`. Its third argument is the region's end, not its size. `hle_oldlayout.c` replaces the two constant pairs with the host's region.
- **SIGBUS in `audren:r` command 7.** SDK 0 leaves address bits 36 to 38 out of its HIPC buffer descriptors. `sf_desc_addr` ORs them back until the address falls inside the guest block.
- **Freeze and then a stack overflow at "Press A".** The game's command-buffer memory callback fences the full chunk (`nvnCommandBufferFenceSync`) on the same buffer before it adds memory; a console keeps room for that record. The host called the callback again from inside it, without end. `cmd_alloc` and `ctl_put` no longer call it while it is running.
- **`FATAL NVN command memory` after the first button press.** The records of that nested fence had no guest range, so their 256 KB host segments were never reclaimed (about 5 per frame, 1 GB in under 500 frames). They are now 4 KB, and a segment with no guest range is freed after 300 frames.
- **Shaders.** `main` and the RomFS keep them in `PK\xff\xff` zips and in a length-prefixed control section (`shader_split.py`); 1,216 shaders.

## Not resolved

- `[RED] NVN address lookup of an unknown name: nvnDeviceWaitForError`.
- `[RED] audren:u: a voice sends to a splitter, which the host does not follow`; music and effects were heard in play, but this was not compared with the original.
- No version string: SDK-dependent behaviour takes the newer SDKs' side.
- Not tested: iPhone, other controllers, a long session, a second language.
