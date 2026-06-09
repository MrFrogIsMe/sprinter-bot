#!/usr/bin/env python3
"""
Sprinter auto-runner (.app 版) — 選單列常駐 + 全域熱鍵。

選單列圖示會顯示目前狀態（▶ 跑 / ⏸ 停 與頻率）。
全域熱鍵（焦點在瀏覽器也有效）:
  Z = 開始 / 暫停 切換
  N = 減慢頻率
  M = 加快頻率
選單也提供同樣操作 + 結束。

原理: pynput 模擬送出 Left / Right 給目前焦點視窗。
授權: 把打包後的 SprinterBot.app 加入
  系統設定 > 隱私權與安全性 > 輔助使用  以及  輸入監控
（授權對象是這個 .app 本身，不依賴終端機歸因）
"""

import threading
import time

import rumps
from pynput.keyboard import Controller, Key, Listener, KeyCode

try:
    from ApplicationServices import (
        AXIsProcessTrusted,
        AXIsProcessTrustedWithOptions,
    )
    _HAS_AX = True
except Exception:
    _HAS_AX = False

    def AXIsProcessTrusted():  # type: ignore
        return True

# ---- 可調參數 ----
START_INTERVAL = 0.03
MIN_INTERVAL = 0.005
MAX_INTERVAL = 0.40
STEP = 0.005
PRESS_HOLD = 0.002
# ------------------

keyboard = Controller()

state = {
    "running": False,
    "interval": START_INTERVAL,
    "alive": True,
}
lock = threading.Lock()


def runner_loop():
    keys = [Key.left, Key.right]
    idx = 0
    while state["alive"]:
        with lock:
            running = state["running"]
            interval = state["interval"]
        if running:
            k = keys[idx % 2]
            keyboard.press(k)
            time.sleep(PRESS_HOLD)
            keyboard.release(k)
            idx += 1
            time.sleep(max(0.0, interval - PRESS_HOLD))
        else:
            time.sleep(0.02)


def rate_text():
    iv = state["interval"]
    cps = 1.0 / iv if iv > 0 else 0
    return f"{iv*1000:.0f}ms / {cps:.0f}鍵每秒"


class SprinterApp(rumps.App):
    def __init__(self):
        super().__init__("Sprinter", title="… Sprinter")
        self.menu = [
            "開始/暫停 (Z)",
            "加快 (M)",
            "減慢 (N)",
            None,
            "請求輔助使用授權",
        ]
        # 背景跑步執行緒
        threading.Thread(target=runner_loop, daemon=True).start()
        # 全域熱鍵監聽執行緒
        threading.Thread(target=self._listen_hotkeys, daemon=True).start()
        # 定時刷新選單列標題
        rumps.Timer(self._refresh, 0.3).start()

    def _refresh(self, _):
        if not AXIsProcessTrusted():
            self.title = "🔒 未授權-點選單"
            return
        flag = "▶" if state["running"] else "⏸"
        self.title = f"{flag} {rate_text()}"

    def _toggle(self):
        with lock:
            state["running"] = not state["running"]

    def _faster(self):
        with lock:
            state["interval"] = max(MIN_INTERVAL, state["interval"] - STEP)

    def _slower(self):
        with lock:
            state["interval"] = min(MAX_INTERVAL, state["interval"] + STEP)

    # --- 選單點擊 ---
    @rumps.clicked("開始/暫停 (Z)")
    def menu_toggle(self, _):
        self._toggle()

    @rumps.clicked("加快 (M)")
    def menu_faster(self, _):
        self._faster()

    @rumps.clicked("減慢 (N)")
    def menu_slower(self, _):
        self._slower()

    @rumps.clicked("請求輔助使用授權")
    def menu_request(self, _):
        granted = AXIsProcessTrusted()
        if _HAS_AX and not granted:
            # 主動彈出系統授權引導框
            AXIsProcessTrustedWithOptions({"AXTrustedCheckOptionPrompt": True})
        msg = ("已授權 ✅，可直接到遊戲按 Z 開始。"
               if granted else
               "尚未授權。系統設定>隱私權與安全性>輔助使用 與 輸入監控\n"
               "把 SprinterBot 打勾，然後從選單 Quit 本程式再重開。")
        rumps.alert(title="輔助使用授權狀態", message=msg)

    # --- 全域熱鍵 ---
    def _listen_hotkeys(self):
        def on_press(key):
            if not state["alive"]:
                return False
            if key in (KeyCode.from_char('z'), KeyCode.from_char('Z')):
                self._toggle()
            elif key in (KeyCode.from_char('n'), KeyCode.from_char('N')):
                self._slower()
            elif key in (KeyCode.from_char('m'), KeyCode.from_char('M')):
                self._faster()
        with Listener(on_press=on_press) as listener:
            listener.join()

    @rumps.clicked("Quit")
    def quit_app(self, _):
        state["alive"] = False
        state["running"] = False
        rumps.quit_application()


if __name__ == "__main__":
    SprinterApp().run()
