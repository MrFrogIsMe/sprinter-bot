#!/usr/bin/env python3
"""
Sprinter auto-runner — 自動交替按左右方向鍵衝刺。

控制鍵（全域監聽，焦點放在瀏覽器也有效）:
  Z = 開始 / 暫停 切換
  N = 減慢頻率（每次按間隔變長）
  M = 加快頻率（每次按間隔變短）
  Esc = 結束程式

原理: 用 pynput 模擬送出方向鍵 Left / Right 給目前焦點視窗，
遊戲收到的事件與真人敲鍵盤無異。

macOS 權限: 第一次執行會被要求開「系統設定 > 隱私權與安全性 >
輔助使用」與「輸入監控」，把執行的終端機 App 勾起來，再重跑。
"""

import sys
import time
import threading

from pynput.keyboard import Controller, Key, Listener, KeyCode

# ---- 可調參數 ----
START_INTERVAL = 0.06   # 初始：每次按鍵間隔（秒），0.06s ≈ 每秒約 16 次切換
MIN_INTERVAL = 0.01     # 最快：間隔下限
MAX_INTERVAL = 0.40     # 最慢：間隔上限
STEP = 0.01             # N / M 每按一次調整的幅度
PRESS_HOLD = 0.005      # 每個方向鍵按下到放開的停留時間
# ------------------

keyboard = Controller()

state = {
    "running": False,      # 是否正在自動跑
    "interval": START_INTERVAL,
    "alive": True,         # 主程式是否存活
}
lock = threading.Lock()


def runner_loop():
    """背景執行緒：當 running 為 True 時，交替送 Left / Right。"""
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


def fmt_rate():
    iv = state["interval"]
    # 一次完整左右循環 = 2 個間隔
    cps = 1.0 / iv if iv > 0 else 0
    return f"間隔={iv*1000:.0f}ms  (約 {cps:.0f} 鍵/秒)"


def on_press(key):
    # 只處理控制鍵；方向鍵由 runner 自己送，不在這裡攔
    if key == KeyCode.from_char('z') or key == KeyCode.from_char('Z'):
        with lock:
            state["running"] = not state["running"]
        print(f"[Z] {'▶ 開始跑' if state['running'] else '⏸ 暫停'}  {fmt_rate()}")
    elif key == KeyCode.from_char('n') or key == KeyCode.from_char('N'):
        with lock:
            state["interval"] = min(MAX_INTERVAL, state["interval"] + STEP)
        print(f"[N] 減慢  {fmt_rate()}")
    elif key == KeyCode.from_char('m') or key == KeyCode.from_char('M'):
        with lock:
            state["interval"] = max(MIN_INTERVAL, state["interval"] - STEP)
        print(f"[M] 加快  {fmt_rate()}")
    elif key == Key.esc:
        print("[Esc] 結束")
        state["alive"] = False
        state["running"] = False
        return False  # 停止 listener


def main():
    print("=" * 50)
    print(" Sprinter 自動跑步腳本")
    print("=" * 50)
    print(" Z = 開始/暫停切換")
    print(" N = 減慢   M = 加快")
    print(" Esc = 結束")
    print("-" * 50)
    print(f" 初始 {fmt_rate()}")
    print(" 把焦點切到遊戲分頁，再按 Z 開始。")
    print("=" * 50)

    t = threading.Thread(target=runner_loop, daemon=True)
    t.start()

    with Listener(on_press=on_press) as listener:
        listener.join()

    state["alive"] = False
    print("已結束。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        state["alive"] = False
        print("\n中斷結束。")
        sys.exit(0)
