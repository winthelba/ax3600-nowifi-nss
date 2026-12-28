#!/usr/bin/env python3
"""Apply the AX3600 No-WiFi + NSS defaults to a fresh LiBwrt 25.12-nss tree.

Works against the latest upstream branch, so weekly builds keep working even
if line numbers shift. Fails loudly if an expected token disappears upstream.
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "openwrt")


def drop_tokens(text: str, tokens: list[str], fname: str) -> str:
    lines = text.splitlines(keepends=True)
    for tok in tokens:
        found = False
        out = []
        for line in lines:
            if tok in line:
                found = True
                new = re.sub(r"(?<!\S)" + re.escape(tok) + r"(?!\S)", "", line)
                new = re.sub(r"[ \t]{2,}", " ", new)
                # line became empty / just a continuation backslash -> drop it
                if new.strip() in ("", "\\"):
                    # previous line ends with a continuation backslash: remove it
                    if out and out[-1].rstrip().endswith("\\"):
                        out[-1] = out[-1].rstrip()[:-1].rstrip() + "\n"
                    continue
                out.append(new)
            else:
                out.append(line)
        if not found:
            raise SystemExit(f"ERROR: token '{tok}' not found in {fname}; upstream layout changed")
        lines = out
    return "".join(lines)


def edit(rel: str, tokens: list[str]) -> None:
    p = ROOT / rel
    orig = p.read_text(encoding="utf-8")
    new = drop_tokens(orig, tokens, rel)
    if new == orig:
        raise SystemExit(f"ERROR: no change applied to {rel}")
    p.write_text(new, encoding="utf-8", newline="\n")
    print(f"patched {rel}: removed {', '.join(tokens)}")


edit(
    "target/linux/qualcommax/Makefile",
    [
        "wpad-openssl",
        "kmod-ath11k",
        "kmod-ath11k-ahb",
        "kmod-ath11k-pci",
        "kmod-qca-nss-drv-wifi-meshmgr",
    ],
)
edit(
    "target/linux/qualcommax/ipq807x/target.mk",
    ["ath11k-firmware-ipq8074"],
)
edit(
    "target/linux/qualcommax/image/ipq807x.mk",
    [
        "ipq-wifi-xiaomi_ax3600",
        "kmod-ath10k-ct-smallbuffers",
        "ath10k-firmware-qca9887-ct",
    ],
)
print("No-WiFi patch applied successfully")
