# MT6897 Warrior Toolkit: The "Lobotomy Protocol"
## Target: Lenovo TB373FU / TB375FC (Dimensity 8300 Ultra / MT6897)
## Status: Public Release v1.0 (March 2026)

### 1. THE PROBLEM
Modern MediaTek V6 (Dimensity) devices have fortified their security chain. The traditional `sn.img` unlock method from Lenovo is often restricted, and standard BROM exploits are hardware-patched. Modification of the `boot.img` (Magisk) triggers a "Red State" boot halt in the Little Kernel (LK).

### 2. THE SOLUTION: THE LOBOTOMY PROTOCOL
This toolkit does not "Unlock" the bootloader in the traditional sense; it performs a **Surgical Lobotomy** on the Little Kernel to neutralize the AVB State Machine.

#### **Key Innovations**:
*   **The Zombie Handshake (Preloader Re-Hook)**: A physical USB re-hook strategy that catches the Preloader with its security gates (TZCC/WDT) neutralized.
*   **The LK Vault**: A surgical 8-byte patch to the LK binary that "vaults" over the Red State trap.
*   **The VBMeta Trinity**: Total suppression of the Android Verified Boot (AVB) system by nullifying the master, system, and vendor VBMeta partitions symmetrically.

### 3. THE TOOLKIT CONTENTS
*   `scripts/UNIVERSAL_LK_PATCHER.py`: A heuristic-based patcher that finds and neuters the AVB check in any MT6897 LK version.
*   `scripts/TRINITY_PATCHER.py`: Generates the "Null Blobs" (Flag 0x03) for the VBMeta Trinity.
*   `docs/TECHNICAL_RATIONALE.md`: The deep-dive theory behind the "Red State" bypass and the "Zombie Handshake."

### 4. USAGE (THE "WARRIOR" METHOD)
1.  **DUMP**: Use `mtkclient` with the "Zombie Handshake" (Unplug/Re-plug) to dump your stock `lk_a`, `vbmeta_a`, `vbmeta_system_a`, and `vbmeta_vendor_a`.
2.  **PATCH**: Run the `UNIVERSAL_LK_PATCHER.py` on your `lk_a` and the `TRINITY_PATCHER.py` to generate your null blobs.
3.  **INJECT**: Flash the patched binaries symmetrically to BOTH slots (`_a` and `_b`) using the "Double Handshake" protocol.

### 5. DISCLAIMER
This is a low-level security research tool. Modifying your bootloader carries a risk of permanent hardware failure ("Black Screen" brick). Proceed only if you have a full ReadBack backup and understand the MTK V6 architecture.

---
**Maintained by the Community for the Community.**
