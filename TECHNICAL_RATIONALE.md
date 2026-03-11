# Universal LK Patcher: Technical Rationale
## Architecture: MediaTek V6 (AArch64)
## Target: Little Kernel (LK) AVB State Machine

### 1. The "Red State" Problem
On modern MediaTek devices (like the Dimensity 8300), the Little Kernel (LK) performs a signature check on the `boot` and `vbmeta` partitions. If the check fails (e.g., due to Magisk rooting), the LK enters a "Red State" loop:
1.  It prints "Red State" to the screen.
2.  It calls `platform_halt()` or enters an infinite `while(1)` loop, preventing the Linux kernel from loading.

### 2. The Logic of the Trap
The LK uses a conditional branch (`B.NE` or `B.EQ`) to decide whether to enter the Red State code path. In the TB373FU/TB375FC (ZUI 17), this happens at offset `0x52ABC`:
*   `0x52AB8`: `04 19 43 7a` (Conditional Selection - preparing the state)
*   `0x52ABC`: `01 02 00 54` (`B.NE +0x40` -> Jump to Red State Trap)

### 3. The Universal Patching Strategy (The Lobotomy)
Instead of searching for a fixed offset (which changes between firmware versions like ZUI 16 and ZUI 17), the patcher uses a **Heuristic Signature Search**:
1.  **Find the String**: Locate the unique "Red State" ASCII string in the binary.
2.  **Find the XREF**: Search for the `ADRP` and `ADD` instructions that load this string's address into a register.
3.  **Find the Branch**: Search backwards from the XREF (usually within 128 bytes) for the first conditional branch (`B.cond`).
4.  **Apply the Vault**: Replace the conditional branch with an unconditional branch (`B`) that points to the "Safe Landing Zone" (the code path that continues the boot process).
### 6. THE PRELOADER RE-HOOK MANDATE (ZOMBIE HANDSHAKE)
On the MT6897 (Dimensity 8300), standard BootROM (BROM) exploits are often unstable or patched. This toolchain operates exclusively via a **Preloader Re-Hook** strategy:
1.  **Stage 1 (The Strike)**: Communicate with the Preloader to neutralize the security gates (TZCC/WDT).
2.  **The Physical Reset**: The user must physically unplug the USB cable.
3.  **Stage 2 (The Zombie Hook)**: Re-plug the cable with Volume Up held. The tool catches the Preloader in a "Zombie" state—hardware is active, but the security controller is lobotomized.
4.  **No BROM**: We avoid BROM entirely to maintain system stability and prevent high-voltage hardware resets that can lead to "Black Screen" bricks.

### 7. THE VBMETA TRINITY (TB373FU SPECIFIC)
...

On the Lenovo TB373FU, security is not consolidated in a single file. To prevent the "Red State" and "Orange State" halts, three distinct partitions must be neutralized:
1.  **`vbmeta`**: The master index.
2.  **`vbmeta_system`**: Verifies the system/product partitions.
3.  **`vbmeta_vendor`**: Verifies the hardware-specific vendor partitions.

**The Nullification Protocol**:
Each of these must be patched to disable both **Verity** (data integrity) and **Verification** (signature checks).

### 5. THE SYMMETRIC STRIKE (SLOT A/B CONSISTENCY)
The MT6897 architecture uses an A/B partition scheme. If the system detects a boot failure on Slot A, it will automatically switch to Slot B. 
*   **The Trap**: If Slot B remains stock/locked, the device will hit the "Red State" loop immediately upon fallback.
*   **The Solution**: Every patch (LK, init_boot, and the VBMeta Trinity) MUST be flashed to both slots (`_a` and `_b`) simultaneously.

### 5. Benefits of this Approach
*   **Version Independent**: Works on ZUI 16 (Android 14) and ZUI 17 (Android 16) by following the logic, not the address.
*   **Surgical**: Minimal impact on the binary (only 8 bytes changed), preserving all other bootloader functions.
*   **Safe**: No need to rely on "leaked" engineering builds that might contain region locks.
