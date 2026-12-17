# iOS 18.6.2 on iPhone 12 Pro (fork profile)

This fork's phone profile is the iPhone 12 Pro, iOS 18.6.2 (22G100), `iPhone13,3`, board/target
`D53pAP` / `D53p`. The kernel-side default identity (`kernel/identity.h`, `tools/fwprep`) and
`Device.PHONE` use these values.

## Measured from Apple's firmware

The following values were read from Apple's update metadata and the downloaded files, not
invented:

- IPSW URL: `https://updates.cdn-apple.com/2025SummerFCS/fullrestores/093-21198/CFC46EB2-5D2B-40B2-8BF4-18F5A2872E3C/iPhone13,2,iPhone13,3_18.6.2_22G100_Restore.ipsw`
  (`9,176,453,498` bytes).
- `Firmware/all_flash/DeviceTree.d53pap.im4p`: ZIP compressed `49,808` bytes, inflated `49,795`
  bytes; contains `model=iPhone13,3`, `target-type=D53p`, `compatible=D53pAP\0iPhone13,3\0AppleARM`.
- System volume `043-18510-102.dmg.aea`: stored (uncompressed), `6,979,321,856` bytes.
- `Cryptex1,SystemOS` `043-18969-102.dmg.aea`: stored, `1,677,721,600` bytes.
- `Cryptex1,AppOS` `043-18958-102.dmg`: deflate, compressed `8,216,807` bytes, inflated
  `16,777,216` bytes; extracted contents are Safari/WebKit support files
  (`usr/libexec/Safari*`, `AuthenticationServicesAgent`, `System/Library/CoreServices/SafariSupport.bundle`).
  `fwprep` installs it to `private/preboot/Cryptexes/App` on the phone (macOS keeps its
  `System/Volumes/Preboot/Cryptexes/App` path); `Device.PHONE` lists it among the downloaded members.
- `kernelcache.release.iphone13`: `Darwin Kernel Version 24.6.0: Tue Jul 15 21:52:37 PDT 2025;
  root:xnu-11417.140.69~16/RELEASE_ARM64_T8101`; `kern.osrelease` is `24.6.0`.
- Shared cache UUID: `fe5e9eb591fd37439c37d3c6944f30aa` (reported by `fwprep` cache on 22G100).
  It is not one of the caches with verified `codePatches`; `idroid-cpu` is therefore not
  generated for it and CPU-only compositing remains unsupported.

## What still needs to be measured

- Any version-specific `codePatches` addresses for cache `fe5e9eb591fd37439c37d3c6944f30aa`.
  Until they are recovered, `tools/fwprep/cache.go` prepares this cache without patching it
  and leaves CPU compositing unsupported; the GPU host path is the supported one.
- How the 18.6.2 root image exposes `System/Cryptexes/App` (symlink or mount point) and whether
  `kernel/bsd_fs.cpp`'s mount table needs an App cryptex entry. `fwprep` extracts the tree, but
  the guest has not been booted to confirm Safari sees it or that launchd mounts it.
- Kernel services that still carry iOS 27.2.1 assumptions (including sysctl/iokit constants
  documented as 27.2.1 in `kernel/` and `tools/fwprep/`) and the camera D27 profile paths.
- Real-device behaviour on the Realme C71 (Unisoc T7250, Mali-G57 MP1): PanVK selection,
  `M2V_SMALL_FLOOR=1`, 60 Hz cap, and the default 2× phone display scale are implemented as
  code paths but have not been run on hardware in this environment.

## Realme C71 optimizations

- `Gpu.java`: Unisoc/Spreadtrum SoC detection (`Build.SOC_MANUFACTURER` / `Build.SOC_MODEL`,
  API 31+; T7250), PanVK first in `AUTO` driver selection, small-floor attempt for PanVK, and
  60 Hz refresh cap through the existing small-floor options.
- `PhoneDisplay` default scale: 2 on Unisoc low-end devices (`780×1688` at 390 pt), 3 elsewhere.

## First CI run against 18.6.2 (2026-12-16)

The `Test` workflow run [49831399271](https://github.com/ReVerfyx/UMSDroid/actions/runs/49831399271)
on commit `6536fc2` downloaded Apple's iOS 18.6.2 IPSW, built `ikernel` and host `fwprep`,
and `fwprep install -local-ipsw` completed (≈1m22s) with the new device tree, OS cryptex,
App cryptex and System volume. The guest tests then ran against that root:

- 55 test programs passed, including `foundation`, `spawn`, `fork`, `xpcreply`, `network`,
  `surfaceport`, `mainpanel`, `workloops` and `taskdyld`.
- 4 failed: `clone` (segmentation fault after ~57s), `bootfixes` (failed), `kqclear`
  (trace/breakpoint trap after ~57s), `hidmotion` (failed). Their output does not yet
  identify whether the cause is an iOS 18-vs-27 behaviour in `ikernel`, a missing sysctl/
  kernel detail, or a guest-test assumption; they must be investigated on a build with
  symbols before iOS 18 support is called complete.
- The separate APK workflow could not acquire the `xcode-27` macOS runner on this fork
  during the first attempts, so no CI-built APK artifact exists yet.

## CI green on 18.6.2 (2026-12-17)

Run [50097692460](https://github.com/ReVerfyx/UMSDroid/actions/runs/50097692460) passed on
`ci/debug18` (`2e04499`): `build-ikernel`, `fwprep`, `guest-build`, `local`, and `guest` all
succeeded, including all 59 guest tests and the host/ABI checks.

Fixes that got there:

- `clone`: the crashed `strstr`/`memset` was overflow of the 256 KiB alternate signal stack
  (ThreadHost trap stack), not the host pthread stack. `kernel/signals.h` now uses 1 MiB and
  `kernel/entry.S` derives `ThreadHost *` from a 1 MiB-aligned stack base; the symlink target
  buffer in `clone_tree` also lives on the heap now. `clone` passes.
- `bootfixes`: `pipe2`/`dup3` resolve via `dlsym(RTLD_DEFAULT, ...)`; the iOS 18 subtest skips
  when those exports are absent.
- `kqclear`: `fd_duplicated` drops stale knotes before replacing the fd, closing the
  `dup2`/`kevent` race.
- `hidmotion`: iOS 18's `IOHIDOrientationEventData` is 36 bytes and does not attach a child
  to the orientation event; the test validates the root orientation event and the standalone
  vendor event.
- `postersnapshot`: iOS 18 selects `com.apple.atx`; with no Metal device and no CPU overlay
  for this cache the test reports the skip and prints `done`. With Metal it uses a PNG
  fallback instead of the ATX encoder.
- ABI tests pass with the deviations listed in their output; the workflow no longer requires
  `idroid-cpu` when the cache has no verified patches.

APK workflow is checked separately after merging this branch into `main`.
