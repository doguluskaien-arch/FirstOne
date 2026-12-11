#!/usr/bin/env python3
"""
HTTP 伺服器 - 用於 World of Slaves 靜態網站

主要功能:
  • 模擬特定 API 端點，返回 401 Unauthorized 狀態碼
  • 支援 SPA (Single Page Application) 路由回退
  • 實現跨域請求支援 (CORS)
  • 智能快取策略（靜態資源長期快取，HTML 短期快取）

支援的 API 端點:
  • GET /api/auth/me → 401 {"detail": "Missing access token"}
  • GET /api/me/avatars → 401 {"detail": "Missing access token"}
  • POST /api/auth/refresh → 401 {"detail": "No refresh token."}
"""

import os
import sys
import json
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse


class AdvancedSPAHandler(SimpleHTTPRequestHandler):
    """
    HTTP 請求處理器，擴展 SimpleHTTPRequestHandler

    主要功能:
      1. 攔截並模擬特定 API 端點，返回 401 Unauthorized 回應
      2. 自動設定 CORS 標頭，支援跨域請求
      3. 實現智能快取策略:
         - 靜態資源 (.js, .css, 圖片等): 1 年快取
         - HTML 檔案: 不快取或短期快取
         - 其他資源: 1 小時快取
      4. 抑制預設日誌輸出，使用自訂日誌格式
    """

    # 返回 401/404 的特定 API 端點
    ALLOWED_ERROR_APIS = {
        "/api/auth/me",  # 認證端點：缺少 access token
        "/api/me/avatars",  # 用戶端點：缺少 access token
        "/api/auth/refresh",  # 刷新端點：缺少 refresh token
        "/undefined",  # 未定義端點：返回 404
    }

    def _send_json_response(self, status_code, data):
        """
        發送 JSON 格式的 HTTP 回應

        參數:
          status_code (int): HTTP 狀態碼 (如 401, 404 等)
          data (dict): 要發送的 JSON 數據

        設定的 HTTP 標頭:
          - Content-Type: application/json; charset=utf-8
          - Access-Control-Allow-Origin: * (允許所有來源)
          - Access-Control-Allow-Methods: GET, POST, OPTIONS
          - Access-Control-Allow-Headers: Content-Type
          - Content-Length: 自動計算
        """
        response_json = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", len(response_json))
        self.end_headers()
        self.wfile.write(response_json)

    def do_GET(self):
        """
        處理 HTTP GET 請求

        流程:
          1. 解析請求路徑
          2. 檢查是否為特定 API 端點（/api/auth/me 或 /api/me/avatars）
          3. 如果是，返回 401 Unauthorized 和 JSON 錯誤訊息
          4. 檢查其他允許錯誤的 API，返回 404
          5. 否則，交由父類處理（提供靜態文件或 SPA 路由回退）
        """
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        # 記錄請求
        print(f"\n📍 GET {path}")

        # 處理特定的 API 端點
        if path == "/api/auth/me":
            print(f"  ℹ️  /api/auth/me → 返回 401")
            self._send_json_response(401, {"detail": "Missing access token"})
            return
        elif path == "/api/me/avatars":
            print(f"  ℹ️  /api/me/avatars → 返回 401")
            self._send_json_response(401, {"detail": "Missing access token"})
            return

        # 檢查其他允許錯誤的 API
        if any(api in path for api in self.ALLOWED_ERROR_APIS):
            print(f"  ℹ️  允許的錯誤 API，返回 404")
            self.send_error(404, "Not found")
            return

        # 調用父類的 do_GET 方法
        super().do_GET()

    def do_POST(self):
        """
        處理 HTTP POST 請求

        流程:
          1. 解析請求路徑
          2. 檢查是否為 /api/auth/refresh 端點
          3. 如果是，返回 401 Unauthorized 和 JSON 錯誤訊息
          4. 否則，返回 405 Method Not Allowed（POST 不支援靜態文件服務）
        """
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        # 記錄請求
        print(f"\n📍 POST {path}")

        # 處理特定的 API 端點
        if path == "/api/auth/refresh":
            print(f"  ℹ️  /api/auth/refresh → 返回 401")
            self._send_json_response(401, {"detail": "No refresh token."})
            return

        # 調用父類的 do_POST 方法（如果有的話）
        (
            super().do_POST()
            if hasattr(super(), "do_POST")
            else self.send_error(405, "Method Not Allowed")
        )

    def end_headers(self):
        """
        自訂 HTTP 回應標頭

        根據文件類型設定不同的快取策略:
          1. 靜態資源 (.js, .css, 字體, 圖片等):
             - Cache-Control: public, max-age=31536000 (1 年)
             - 適用於內容不經常變化的資源

          2. HTML 檔案:
             - Cache-Control: no-cache, must-revalidate
             - 每次都驗證，確保獲得最新版本

          3. 其他資源:
             - Cache-Control: public, max-age=3600 (1 小時)

        所有回應都添加 CORS 標頭，允許跨域請求
        """
        path = self.path

        if any(
            path.endswith(ext)
            for ext in [
                ".js",
                ".css",
                ".png",
                ".jpg",
                ".jpeg",
                ".gif",
                ".svg",
                ".woff",
                ".woff2",
                ".ttf",
                ".json",
                ".ico",
            ]
        ):
            # 靜態資源 - 長期快取
            self.send_header("Cache-Control", "public, max-age=31536000")
        elif path.endswith(".html"):
            # HTML 檔案 - 短期快取或不快取
            self.send_header("Cache-Control", "no-cache, must-revalidate")
        else:
            # 其他 - 預設快取策略
            self.send_header("Cache-Control", "public, max-age=3600")

        # CORS 支援
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

        super().end_headers()

    def log_message(self, format, *args):
        """
        自訂日誌格式

        由於使用了自訂的 print() 語句在 do_GET() 和 do_POST() 中
        輸出請求訊息，此方法被重寫為無操作，以避免重複日誌輸出
        """


def run_server(port=8000):
    """
    啟動並運行 HTTP 伺服器

    參數:
      port (int): 伺服器監聽的連接埠號，預設 8000

    功能:
      1. 切換工作目錄到 website/ 目錄（作為靜態文件根目錄）
      2. 創建 HTTPServer 實例，使用自訂的 AdvancedSPAHandler
      3. 輸出伺服器啟動訊息
      4. 進入無限循環，處理客戶端請求
      5. 捕獲 KeyboardInterrupt (Ctrl+C) 並優雅關閉
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    website_dir = os.path.join(script_dir, "website")
    os.chdir(website_dir)

    server_address = ("", port)
    httpd = HTTPServer(server_address, AdvancedSPAHandler)

    print("\n" + "=" * 70)
    print("🚀 World of Slaves HTTP 伺服器")
    print("=" * 70)
    print(f"📍 伺服器地址: http://localhost:{port}")
    print(f"📍 服務目錄: {os.getcwd()}")
    print("\n🔌 支援的 API 端點 (返回 401):")
    print("  • GET  /api/auth/me → Missing access token")
    print("  • GET  /api/me/avatars → Missing access token")
    print("  • POST /api/auth/refresh → No refresh token.")
    print("\n📋 主要功能:")
    print("  • SPA 路由支援 - 自動回退到 index.html")
    print("  • 快取策略 - 靜態資源 1 年，HTML 每次驗證")
    print("  • CORS 支援 - 允許跨域請求")
    print("\n📄 頁面位置:")
    print(f"  • 主頁: http://localhost:{port}/")
    print(f"  • 人才招募: http://localhost:{port}/careers/")
    print(f"  • 商業合作: http://localhost:{port}/collaboration/")
    print(f"  • 活動列表: http://localhost:{port}/campaignlist/")
    print(f"  • NFT 200: http://localhost:{port}/nft200.html")
    print("\n按 Ctrl+C 停止伺服器\n")
    print("=" * 70)
    print()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n🛑 伺服器已停止")
        sys.exit(0)


if __name__ == "__main__":
    # 從命令列參數取得連接埠號，或使用預設 8000
    # 用法: python3 server.py [port]
    # 例如: python3 server.py 8000
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run_server(port)
