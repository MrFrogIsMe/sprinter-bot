# SprinterBot

自動交替按左右方向鍵，玩 CrazyGames [Sprinter](https://www.crazygames.com/game/sprinter)
之類「狂按左右鍵跑步」的網頁遊戲。macOS 選單列常駐 app，全域熱鍵控制。

> 僅支援 Apple Silicon（M 系列）Mac。Intel Mac、Windows、Linux 不適用。

## 控制鍵

選單列圖示常駐於螢幕右上角（不在 Dock）。以下熱鍵全域有效，焦點在瀏覽器也能用：

| 鍵 | 功能 |
|----|------|
| Z  | 開始 / 暫停切換 |
| N  | 減慢頻率 |
| M  | 加快頻率 |

選單列標題即時顯示狀態：
- `🔒 未授權-點選單` — 尚未授權
- `⏸ 30ms / 33鍵每秒` — 已授權、暫停中
- `▶ 30ms / 33鍵每秒` — 自動跑步中

預設 30ms（約 33 鍵/秒），可加速到 5ms（約 200 鍵/秒）。

---

## 給使用者（下載即用）

1. 到 [Releases](../../releases) 下載 `SprinterBot.zip`，解壓得到 `SprinterBot.app`。
2. 第一次打開會被 macOS Gatekeeper 擋（未公證）。右鍵 → 打開，或到
   系統設定 → 隱私權與安全性 → 「仍要打開」。
   若提示「app 已損毀」，先在終端機執行：
   ```
   xattr -dr com.apple.quarantine /path/to/SprinterBot.app
   ```
3. 打開後點選單列 SprinterBot → 「請求輔助使用授權」，然後到
   系統設定 → 隱私權與安全性，把 SprinterBot 加入並打勾：
   - 輔助使用
   - 輸入監控
4. **授權後務必 Quit app 再重開**（TCC 授權對執行中的 process 不生效）。
   選單列顯示 `⏸ 30ms / 33鍵每秒` 即成功。
5. 切到遊戲分頁讓它是焦點，按 Z 開始。

完整圖文說明見 Release 附帶的 `使用說明.txt`。

---

## 給開發者（從原始碼打包）

需要 macOS + python.org 的 Framework Python（TCC 授權最穩定，勿用 uv 內建 Python）。

```bash
# 建 venv（用 Framework Python）
/usr/local/bin/python3.13 -m venv venv-fw
venv-fw/bin/pip install -U pip pynput rumps pyinstaller

# 打包
venv-fw/bin/pyinstaller --noconfirm SprinterBot.spec
# 產出 dist/SprinterBot.app

# 打包成可發布的 zip（用 ditto 保留 app metadata）
cd dist && ditto -c -k --sequesterRsrc --keepParent SprinterBot.app SprinterBot.zip
```

### 關鍵坑

- **重簽會讓授權失效**：PyInstaller 每次打包簽章 CDHash 都會變，macOS TCC 認 CDHash，
  舊授權會對不上、顯示「已授權卻仍未授權」。重新打包後執行：
  ```
  tccutil reset Accessibility com.pengqize.sprinterbot
  tccutil reset ListenEvent  com.pengqize.sprinterbot
  ```
  再重新授權一次。
- **py2app 已棄用**：py2app 0.28 與新版 setuptools 不相容（`install_requires is no longer supported`），
  本專案改用 PyInstaller。
- **Warp / VS Code 終端機授權歸因差**：開發階段直接跑腳本時，用內建 Terminal.app
  比 Warp 容易拿到輔助使用授權。打包成 .app 後則授權 app 自己，不受此影響。

## 檔案說明

- `sprinter_app.py` — 選單列 app 主程式（rumps + pynput）。
- `sprinter_bot.py` — 純終端機版（無 GUI，開發/測試用）。
- `check_trust.py` — 檢查並主動請求輔助使用授權的小工具。
- `SprinterBot.spec` — PyInstaller 打包設定。
