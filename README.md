# 《末日危城 3》（Dungeon Siege III）完整台灣正體中文補丁與工具集

本專案提供 **《末日危城 3》（Dungeon Siege III）本篇** 暨 **《太陽寶藏》（Treasures of the Sun）DLC** 的完整台灣正體中文（繁體中文）在地化補丁，並開源針對黑曜石（Obsidian Entertainment）Onyx 引擎 `.std` 二進位字串檔的解包與無損重建工具。

---

## 補丁特色

* **100% 完整覆蓋（含 DLC）**：在原始本篇基礎上，完整補齊遊戲本篇遺漏片段與《太陽寶藏》DLC 全部主線／支線劇情對話、過場字幕、任務日誌與書信典籍。
* **系統與裝備全中文化**：包含全角色技能與天賦樹說明、動態按鍵教學提示、說明主題百科、NPC 與怪物名稱、物件互動調查旁白，以及全部隨機掉落裝備前後綴詞綴。
* **台灣正體中文用語與專有名詞統一**：統一全遊戲角色、地名與陣營譯名（如：奧多、馬丁、卡特琳娜、安賈莉、萊因哈特、簡恩·卡辛德、渡鴉溪、石橋鎮、輝光礦坑等），修正早期簡轉繁遺留的錯別字與機翻語病。
* **純淨無篡改**：不修改任何遊戲執行檔（`.exe`），完全相容 Steam 正版與成就系統。

---

## 安裝教學

1. 前往本頁面右側的 **[Releases](../../releases)** 頁面，下載最新版本的 `DS3_TW_Patch.zip`。
2. 解壓縮後，你會看到 `global` 與 `gui` 兩個資料夾。
3. 開啟 Steam，對《末日危城 3》點擊右鍵 -> **管理** -> **瀏覽本機檔案**，進入遊戲主目錄下的 **`data`** 資料夾（路徑通常為 `Steam\steamapps\common\Dungeon Siege III\data`）。
4. 將解壓縮出來的 **`global`** 與 **`gui`** 兩個資料夾複製貼上到 **`data`** 資料夾內（若系統詢問是否覆蓋檔案，請選擇「**全部取代**」）。
5. 啟動遊戲即可享受完整台灣正體中文介面！

---

## 已知問題

### 存檔／讀檔畫面時間顯示方塊亂碼（如 `□U□□ 07:46`）
* **原因說明**：此為《末日危城 3》遊戲引擎本身的底層限制（即使在純英文原版下亦會發生）。遊戲在讀取系統時間時會呼叫舊版 Windows ANSI API（`GetTimeFormatA`），導致台灣繁體中文 Windows 預設的 Big5 編碼「上午／下午」無法被遊戲內的 UTF-8 字型正確解析。

---

## 開發者與社群協作（工具使用說明）

如果你在遊玩過程中發現錯別字，或想微調特定名詞翻譯，歡迎直接修改 `translations/` 資料夾內的對應 `.json` 檔案並提交 Pull Request（PR），或使用 `tools/` 內的腳本自行重新編譯：

### 專案目錄與雙語對照查詢（`search_text.py`）

- `reference/en/`：存放遊戲原版英文解包字串（`*_en.json`），僅供翻譯校對與語意參考，不參與補丁編譯（原始英文文本版權歸 Square Enix 與 Obsidian Entertainment 所有）。
- 若要快速比對某句話的英文原文與現行繁中譯文，可使用內建雙語查詢工具（支援英文、中文或 String ID）：

```bash
python3 tools/search_text.py "Handcannon"
python3 tools/search_text.py "37149"
```

### `.std` 檔案二進位格式說明
Onyx 引擎的 `.std` 字串檔結構如下：
* `0x00 - 0x09`：10 Bytes 檔頭（包含魔數與版本資訊，其中 `0x06 - 0x09` 為 `uint32` 小端序字串總數 `count`）。
* `0x0A` 起：連續 `count` 筆 20-Byte 索引表，每筆結構為 `<IIIII`（`StringID`、`ByteLength`、`CharLength`、`Offset`、`Reserved`）。
* 資料區前後皆以 `0x0D 0x0C 0x0B 0x0A` 作為分隔標記，每條字串以 UTF-8 編碼儲存並以 `0x00` 結尾。

### 1. 解包 `.std` 查詢原文與 String ID（`unpack_std.py`）
若你想修改的對話或介面文字目前不在 `translations/` 的 JSON 檔中，可先使用此工具將 `.std` 匯出為純文字 JSON 查詢其 `檔名|ID`（本工具僅使用 Python 3 內建標準函式庫，無需安裝任何第三方套件）：

```bash
# 匯出全部字串（含已翻譯的繁體中文）至 unpacked_json/ 資料夾
python3 tools/unpack_std.py --strings patch/global/strings --out unpacked_json

# 僅匯出尚未翻譯的純英文條目
python3 tools/unpack_std.py --strings patch/global/strings --out unpacked_json --only-en
```

查到對應的 `"檔名.std|ID"` 後，只需將該條目新增至 `translations/` 內的任意 `*_tw.json` 檔案中並提交 Pull Request 即可。

### 2. 重新編譯打包補丁（`build_patch.py`）
修改完 `translations/` 內的 JSON 檔案後，可執行以下指令在本地端測試編譯回 `.std`：

```bash
python3 tools/build_patch.py --trans translations --strings patch/global/strings
```

### 專有名詞翻譯規範（台灣正體中文統一標準）

為維持全遊戲文本一致性，提交翻譯修正（PR）時請務必遵循以下已定案之台灣正體中文譯名，避免混用其他地區譯名或簡化字：

* **主要人物**：
  * **奧多**（Odo）、**馬丁·吉斯卡爾**（Marten Guiscard）、**盧卡斯**（Lucas）、**卡特琳娜**（Katarina）、**安賈莉**（Anjali）、**萊因哈特**（Reinhart）
  * **簡恩·卡辛德**（Jeyne Kassynder）、**拉賈妮**（Rajani）、**休·蒙巴倫**（Hugh Montbarron）、**史蒂芬·岡德里克**（Stephan Gunderic）、**阿莉絲**（Alise）
  * **拉札爾·巴斯利**（Lazar Bassili）、**蘿絲琳女王**（Queen Roslyn）、**菲尼亞斯**（Phineas）、**德馮西**（Devonsey）、**伊布森**（Ibsen）
  * **斯韋特科格**（Sweatcog）、**翩翩老紳士／阿尚博**（Dapper Old Gent / Archambault）、**菲德爾威克**（Fiddlewick）、**泥溝**（Mudgutter）、**卡塞爾**（Kassel）、**沃爾夫**（Wulf）
  * **艾莉諾修女**（Sister Eleanor）、**科尼利厄斯修士**（Brother Cornelius）、**莫洛奇**（Molochi）、**艾蒂安·杜·馬奈**（Etienne du Marnay）
* **地名、勢力與種族**：
  * **艾柏**（Ehb）、**盧肯瓦爾**（Rukkenvahl）、**渡鴉溪**（Raven's Rill）、**哀慟林**（Mournweald）、**石橋鎮**（Stonebridge）、**輝光礦坑**（Glitterdelve）
  * **聖血墓穴**（Crypts of the Sacred Blood）、**阿蘇奈尖塔**（Spire of Azunai）、**阿拉諾伊沙漠**（Aranoi Desert）
  * **萊斯坎齊**（Lescanzi）、**阿蘇奈**（Azunite）、**先民**（First People）、**達肯威爾獸**（Dakkenweyr）、**水鬼**（Vodyanoi）、**塞克族**（Seck）
* **裝備詞綴規範**：
  * 所有 `"of ..."` 後綴詞條一律採用無前導空白的全形括號格式（例如：`手砲（狂怒）`、`雙管霰彈槍（迅捷）`）。

### 提交翻譯修正（Pull Request 規範）
* **僅需修改純文字 JSON**：請直接編輯 `translations/` 資料夾內對應的 `*_tw.json` 檔案。
* **請勿提交二進位檔案**：請勿直接修改或上傳 `patch/` 內的 `.std` 檔案（發布新版本時，GitHub Actions 會自動從 `translations/` 編譯並打包最新補丁）。
* 提交 PR 後，系統會自動執行 CI 檢查驗證 JSON 格式與編譯狀態，通過綠燈後即可等待審核合併。

---

## 致謝

* **原始基礎譯文致謝**：特別感謝當年製作遊戲本篇中文化基礎的 **3DM 蒹葭漢化組／軒轅漢化組聯合漢化補丁 V1.0** 團隊（策劃：不死鳥；技術：Noword；翻譯與校對團隊），為《末日危城 3》中文化奠定了珍貴的開端。
* **台灣正體中文完整重製、DLC 補完與工具開發**：由專案維護者與 AI 協作共同完成本篇漏翻修復、《太陽寶藏》DLC 全文本精翻、字型與專有名詞統一，以及 `.std` 封包處理工具開發。
* **授權條款**：本專案之 Python 處理工具與增補譯文以 **MIT License** 釋出，歡迎自由分享與改進，請勿用於商業用途。
