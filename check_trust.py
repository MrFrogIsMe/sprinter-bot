#!/usr/bin/env python3
"""檢查並主動請求 macOS 輔助使用授權。

跑這支會：
1. 印出目前是否被信任 (AXIsProcessTrusted)
2. 若未授權，主動彈出系統的「請在輔助使用中允許」對話框
   （AXIsProcessTrustedWithOptions + kAXTrustedCheckOptionPrompt）
3. 印出目前正在執行的 binary 真身路徑，方便你比對授權清單
"""
import os
import sys

from ApplicationServices import (
    AXIsProcessTrusted,
    AXIsProcessTrustedWithOptions,
)

print("running binary:", os.path.realpath(sys.executable))
print("AXIsProcessTrusted() =", AXIsProcessTrusted())

# 主動請求授權：帶 prompt 選項會讓系統彈出授權引導對話框
# key 名稱為 "AXTrustedCheckOptionPrompt"
options = {"AXTrustedCheckOptionPrompt": True}
trusted = AXIsProcessTrustedWithOptions(options)
print("AXIsProcessTrustedWithOptions(prompt=True) =", trusted)

if trusted:
    print("\n✅ 已被信任，可以直接跑 sprinter_bot.py")
else:
    print("\n⚠️  尚未授權。系統應已彈出對話框（或請手動到")
    print("   系統設定 > 隱私權與安全性 > 輔助使用）。")
    print("   授權後，務必【完全關閉終端機再重開】重跑本腳本確認變 True。")
