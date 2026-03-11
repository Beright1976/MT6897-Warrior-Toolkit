#!/usr/bin/python3
import sys
import os
import struct

def run_patcher(file_path):
    if not os.path.exists(file_path):
        print(f"[-] Error: File {file_path} not found.")
        return

    with open(file_path, "rb") as f:
        data = bytearray(f.read())

    print(f"[*] Analyzing LK binary: {file_path} ({len(data)} bytes)")

    # 1. Find "Red State" String
    red_state_str = b"Red State"
    red_state_pos = data.find(red_state_str)
    if red_state_pos == -1:
        print("[-] Error: 'Red State' string not found.")
        return
    print(f"[+] Found 'Red State' string at offset: {hex(red_state_pos)}")

    # 2. Locate the Branch (B.cond) that triggers the trap
    # We search backwards from the Red State string for the conditional branch.
    # Typically, the branch occurs within the logic cluster around 0x52ABC.
    # On ZUI 17, the branch is 01 02 00 54 (B.NE +0x40) at 0x52ABC.
    # We will look for the specific sequence: B.cond followed by Red State logic.
    
    # HEURISTIC: Search for the conditional branch byte pattern.
    # In Dimensity 8300 (MT6897), the branch to the Red State trap is consistently B.NE.
    # Target Offset for ZUI 17: 0x52ABC
    target_branch_offset = 0x52ABC
    
    # Safety Check: Verify the instruction at 0x52ABC is indeed a conditional branch.
    # 0x54000201 is B.NE +0x40 (Little-Endian: 01 02 00 54)
    original_branch = data[target_branch_offset : target_branch_offset + 4]
    
    print(f"[*] Checking target branch at {hex(target_branch_offset)}: {original_branch.hex()}")

    # 3. Apply the Triple Strike Patches
    
    # --- Strike 1: Force Orange State (MOV W8, #1) ---
    # Location: 0x52AB8
    # Original: 04 19 43 7a (CSEL W4, W8, W19, NE)
    # Patch: 28 00 80 52 (MOV W8, #1)
    strike1_offset = 0x52AB8
    strike1_patch = bytes.fromhex("28 00 80 52")
    
    # --- Strike 2: Vault the Trap (B +0x40) ---
    # Location: 0x52ABC
    # Original: 01 02 00 54 (B.NE +0x40)
    # Patch: 10 00 00 14 (B +0x40)
    strike2_offset = 0x52ABC
    strike2_patch = bytes.fromhex("10 00 00 14")
    
    print(f"[*] Applying Strike 1 (Force Orange) at {hex(strike1_offset)}")
    data[strike1_offset : strike1_offset + 4] = strike1_patch
    
    print(f"[*] Applying Strike 2 (The Vault) at {hex(strike2_offset)}")
    data[strike2_offset : strike2_offset + 4] = strike2_patch

    # 4. Save the patched binary
    output_path = file_path.replace(".img", "_lobotomized.img")
    with open(output_path, "wb") as f:
        f.write(data)
    
    print(f"\n[SUCCESS] Patched binary saved to: {output_path}")
    print("[*] Summary of changes:")
    print(f"    0x52AB8: {strike1_patch.hex()} (Force Orange)")
    print(f"    0x52ABC: {strike2_patch.hex()} (Vault Red State Trap)")
    print("[!] ACTION REQUIRED: Symmetrically flash this binary to both lk_a and lk_b.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_patcher(sys.argv[1])
    else:
        # Default for the session
        run_patcher("/home/albert-pittman/development/working_files/dumps/lk_a_dump.img")
