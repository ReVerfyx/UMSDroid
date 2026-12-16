// SPDX-License-Identifier: GPL-3.0-or-later

// Which device the firmware in the root is for: what sysctl and the framebuffer report.
// fwprep writes it beside the IOKit registry (/System/Library/Caches/idroid/identity, lines
// of key=value) from the device tree and the root's SystemVersion.plist; a root without
// the file is the phone's (iPhone 12 Pro, iPhone13,3, D53pAP on iOS 18.6.2 / 22G100).
// The kernel string and 24.6.0 are from the 22G100 kernelcache.release.iphone13 (see
// docs/ios18-iphone12.md); the iPhone 14 profile this fork replaces was 27.2.1 / 24B156.
#pragma once
#include <cstdint>

namespace idroid::identity {

struct Identity {
  char machine[32] = "iPhone13,3";      // hw.machine, hw.product
  char board[32] = "D53pAP";            // hw.model, hw.target
  char target_type[32] = "D53p";        // hw.targettype
  char hostname[32] = "iPhone";
  char os_build[32] = "22G100";         // kern.osversion
  char os_version[32] = "18.6.2";       // kern.osproductversion
  char os_release[32] = "24.6.0";       // kern.osrelease
  char kern_version[192] =
      "Darwin Kernel Version 24.6.0: Tue Jul 15 21:52:37 PDT 2025; root:xnu-11417.140.69~16/RELEASE_ARM64_T8101";
  uint32_t panel_width = 1170, panel_height = 2532, panel_ppi = 460;
};

// Optional phone display for this boot. The dimensions are backing pixels.
bool configure_display(const char* spec);
unsigned display_scale();

// Read once a process, from the root set at start.
const Identity& get();
// Whether the root is a phone's (the firmware iDroid was made for), a watch's, or a Mac's.
bool phone();
bool watch();
bool mac();
// Whether the root's system is iOS, a phone's or an iPad's (iPadOS): what the two have in
// common and a watch's has not (launchd's personas).
bool ios();

}  // namespace idroid::identity
