# fastapi-hello

一個最小的 FastAPI 範例應用，可在本地執行並部署到 [Render](https://render.com)。

## 需求

- Python 3.9+
- pip

## 安裝

建議使用虛擬環境以避免與系統套件衝突：

```bash
python -m venv venv
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

## 本地執行

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

啟動後開啟 http://127.0.0.1:8000 ，或用 `python main.py` 直接執行（預設 port 8000）。

互動式 API 文件：http://127.0.0.1:8000/docs

## API 端點

| 方法 | 路徑 | 回應 |
|------|--------|--------------------------|
| GET  | `/`      | `{"message": "Hello"}` |
| GET  | `/hello` | `{"message": "Hello"}` |

## 部署到 Render

專案已包含 [`render.yaml`](render.yaml)，可用 Render 的 Blueprint 直接部署：

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

Render 會透過 `$PORT` 環境變數指定監聽的 port，因此部署時使用 `0.0.0.0` 而非 `127.0.0.1`。

## 專案結構

```
.
├── main.py           # FastAPI 應用程式
├── requirements.txt  # Python 依賴
├── render.yaml       # Render 部署設定
└── README.md
```
