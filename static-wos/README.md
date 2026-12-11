# World of Slaves 靜態網站 - CloudFront 部署

> 🚀 worldofslaves.io 完整靜態前端資源包，已通過 AWS CloudFront 成功部署
> **Live URL:** https://cdn.cloudfront.net

## 📦 項目結構

```
dump-wos/
├── README.md              # 本文件
├── server.py              # HTTP 伺服器（支援 SPA、API 模擬、快取策略）
├── website/               # 靜態網站資源（已部署到 CloudFront）
│   ├── index.html         # 主頁
│   ├── careers/           # 人才招募頁面
│   ├── collaboration/     # 商業合作頁面
│   ├── campaignlist/      # 活動列表頁面
│   ├── nft200.html        # NFT 200 專頁
│   ├── manifest.json      # PWA 應用清單
│   ├── favicon.ico        # 網站圖標
│   ├── static/            # CSS、JS、媒體資源
│   ├── fonts/             # Roboto 字體
│   ├── home/              # HLS 影片文件 (m3u8, ts)
│   ├── 800/               # NFT 元數據目錄
│   ├── locales/           # 多語言翻譯 (en, zh, zh-TW)
│   ├── skuld/             # Skuld API 設定
│   └── api/               # API 設定
│
└── cloudfront/            # AWS CloudFront 設定
    └── functions/         # Lambda@Edge 函數
        └── viewer-request/
            └── static-wos-api-http401.js
```

## 🎯 快速開始

### 本地測試伺服器

```bash
# 啟動伺服器（預設連接埠 8000）
python3 server.py 8000

# 指定其他連接埠
python3 server.py 8888

# 在瀏覽器訪問
http://localhost:8000/
```

### 伺服器支援的功能

✅ **SPA 路由支援** - 自動回退到 index.html
✅ **API 端點模擬** - 模擬特定 API 返回 401 Unauthorized
✅ **JSON 回應** - 返回格式化的 JSON 錯誤訊息
✅ **跨域支援 (CORS)** - 所有請求都援跨域
✅ **智能快取策略** - 靜態資源 1 年，HTML 每次驗證

## 🔌 API 端點

| 端點 | 方法 | 狀態碼 | 回應 |
|------|------|--------|------|
| `/api/auth/me` | GET | 401 | `{"detail": "Missing access token"}` |
| `/api/me/avatars` | GET | 401 | `{"detail": "Missing access token"}` |
| `/api/auth/refresh` | POST | 401 | `{"detail": "No refresh token."}` |

## 🧪 測試命令

```bash
# 測試主頁
curl http://localhost:8000/

# 測試認證端點 (GET)
curl http://localhost:8000/api/auth/me

# 測試頭像端點 (GET)
curl http://localhost:8000/api/me/avatars

# 測試刷新令牌 (POST)
curl -X POST http://localhost:8000/api/auth/refresh

# 測試視頻文件
curl http://localhost:8000/home/comp15_h264.m3u8

# 查看完整 JSON 回應
curl -s http://localhost:8000/api/auth/me | jq
```

## 📁 核心文件說明

### `server.py` - HTTP 伺服器

完整的本地開發伺服器實現，擴展 Python 的 SimpleHTTPRequestHandler。

**主要功能：**
1. 攔截並模擬特定 API 端點，返回 401 Unauthorized 回應
2. 自動設置 CORS 標頭，支援跨域請求
3. 實現智能快取策略：
   - 靜態資源 (.js, .css, 字體, 圖片等): 1 年快取
   - HTML 檔案: 短期快取/每次驗證
   - 其他資源: 1 小時快取
4. 抑制預設日誌輸出，使用自訂格式
5. 支援 SPA 路由回退和 JSON 回應

**命令行用法：**
```bash
python3 server.py [port]
python3 server.py 8000        # 使用 8000 連接埠（預設）
python3 server.py 8888        # 使用 8888 連接埠
```

### `website/` 目錄

完整的靜態網站資源，包含：

- **HTML 頁面** 
  - `index.html` - 主頁
  - `careers/index.html` - 人才招募
  - `collaboration/index.html` - 商業合作
  - `campaignlist/index.html` - 活動列表
  - `nft200.html` - NFT 200 專頁

- **靜態資源**
  - `static/js/` - JavaScript 編譯文件
  - `static/css/` - 樣式表
  - `static/media/` - 圖片和媒體文件

- **視頻文件** - HLS 格式
  - `home/comp15_h264.m3u8` - 主播放列表
  - `home/comp15_h264_*.ts` - 媒體片段

- **多語言支援**
  - `locales/en/` - 英文
  - `locales/zh/` - 簡體中文
  - `locales/zh-TW/` - 繁體中文

- **NFT 數據** - `800/` 目錄下的元數據和圖片

### `cloudfront/` 目錄

AWS CloudFront 設定和 Lambda@Edge 函數。

## 📊 伺服器啟動訊息示例

```
🚀 World of Slaves HTTP 伺服器
======================================================================
📍 伺服器地址: http://localhost:8000
📍 服務目錄: dump-wos/website

🔌 支援的 API 端點 (返回 401):
  • GET  /api/auth/me → Missing access token
  • GET  /api/me/avatars → Missing access token
  • POST /api/auth/refresh → No refresh token.

📋 主要功能:
  • SPA 路由支援 - 自動回退到 index.html
  • 快取策略 - 靜態資源 1 年，HTML 每次驗證
  • CORS 支援 - 允許跨域請求

📄 頁面位置:
  • 主頁: http://localhost:8000/
  • 人才招募: http://localhost:8000/careers/
  • 商業合作: http://localhost:8000/collaboration/
  • 活動列表: http://localhost:8000/campaignlist/
  • NFT 200: http://localhost:8000/nft200.html

按 Ctrl+C 停止伺服器
======================================================================
```

## 🌐 生產部署

**CloudFront 域名：** https://cdn.cloudfront.net

所有 `website/` 目錄下的內容已部署到 AWS CloudFront，可通過上述域名訪問。

### 部署設定

- **Lambda@Edge 函數** - 在 `cloudfront/functions/viewer-request/` 中設定
- **所有靜態資源** - 通過 CloudFront 分發
- **CORS 支援** - 在 Lambda@Edge 中設定

## 📝 技術訊息

**技術棧：**
- Python 3.9+ (SimpleHTTPServer)
- HTTP/1.0 協議
- JSON API 支援
- CORS 跨域資源共享

**快取策略：**
| 資源類型 | 快取時間 | 說明 |
|---------|---------|------|
| 靜態資源 (JS, CSS, 字體, 圖片) | 1 年 | max-age=31536000 |
| HTML 文件 | 每次驗證 | no-cache, must-revalidate |
| 其他資源 | 1 小時 | max-age=3600 |

## 🛠️ 故障排除

**伺服器無法啟動？**
```bash
# 檢查連接埠是否被占用
lsof -i :8000

# 使用其他連接埠
python3 server.py 9000
```

**API 端點返回 404？**
- 確認請求路徑完全匹配（區分大小寫）
- 檢查伺服器日誌輸出中的請求訊息

**CORS 錯誤？**
- 伺服器已設置 CORS 頭：`Access-Control-Allow-Origin: *`
- 如果仍有問題，檢查瀏覽器控制台的詳細錯誤訊息

## 📝 版本訊息

- **項目名稱：** World of Slaves 靜態網站
- **部署平台：** AWS CloudFront
- **本地開發伺服器：** Python3 HTTP 伺服器
- **最後更新：** 2025-10-17
- **狀態：** 生產環境運行中 ✅

---

**需要幫助？**
1. 按 Ctrl+C 停止伺服器
2. 查看伺服器日誌輸出診斷問題
3. 檢查 `server.py` 中的 ALLOWED_ERROR_APIS 設定
4. 驗證 `website/` 目錄結構完整性
