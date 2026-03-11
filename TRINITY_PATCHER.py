#!/usr/bin/python3
import os
import struct

def create_null_vbmeta(output_path):
    """
    Creates a surgical 256-byte 'Null' VBMeta header.
    Flags: 0x03 (DISABLE_VERITY | DISABLE_VERIFICATION)
    """
    # Standard AVB header structure for MTK V6
    header = bytearray(256)
    header[0:4] = b"AVB0" # Magic
    header[4:8] = struct.pack(">I", 1) # Major Version
    header[8:12] = struct.pack(">I", 0) # Minor Version
    header[120:124] = struct.pack(">I", 3) # FLAGS: Disable Verity & Verification
    
    with open(output_path, "wb") as f:
        f.write(header)
    print(f"[+] Created Null VBMeta: {output_path}")

def patch_trinity():
    output_dir = "/home/albert-pittman/development/working_files/SYMMETRIC_STRIKE"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    trinity_files = [
        "vbmeta_a.img", "vbmeta_b.img",
        "vbmeta_system_a.img", "vbmeta_system_b.img",
        "vbmeta_vendor_a.img", "vbmeta_vendor_b.img"
    ]

    print("[*] Starting VBMeta Trinity Nullification for TB373FU...")
    
    for filename in trinity_files:
        create_null_vbmeta(os.path.join(output_dir, filename))

    print("\n[SUCCESS] The Trinity has been neutralized.")
    print(f"[*] Patched files located in: {output_dir}")
    print("[!] ACTION: Flashing these along with the lobotomized LK to BOTH slots.")

if __name__ == "__main__":
    patch_trinity()
