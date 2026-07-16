# Books CRUD API

一個以 FastAPI + SQLModel 實作的書籍 CRUD API 範例，可在本地執行並部署到 [Render](https://render.com)。資料庫依環境自動切換：**本地用 SQLite，Render 上用 PostgreSQL**。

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

啟動後開啟 <http://127.0.0.1:8000> ，或用 `python main.py` 直接執行（預設 port 8000）。

互動式 API 文件：<http://127.0.0.1:8000/docs>

## API 端點

| 方法   | 路徑              | 說明                         |
|--------|-------------------|------------------------------|
| GET    | `/`               | 服務資訊                     |
| GET    | `/books`          | 列出所有書籍                 |
| POST   | `/books`          | 新增書籍（回傳 201）         |
| GET    | `/books/{id}`     | 取得單一書籍                 |
| PUT    | `/books/{id}`     | 整筆取代書籍                 |
| PATCH  | `/books/{id}`     | 部分更新書籍                 |
| DELETE | `/books/{id}`     | 刪除書籍（回傳 204）         |

找不到的 `id` 會回傳 `404`；欄位驗證失敗（如空白 `title`）回傳 `422`。

### Book 資料格式

```json
{
  "id": 1,
  "title": "The Pragmatic Programmer",
  "author": "Andrew Hunt",
  "year": 1999,
  "description": null
}
```

建立/取代時只需傳 `title`、`author`（必填）與選填的 `year`、`description`，`id` 由伺服器自動產生。

### 範例

```bash
# 新增
curl -X POST http://127.0.0.1:8000/books \
  -H "Content-Type: application/json" \
  -d '{"title":"Clean Code","author":"Robert Martin","year":2008}'

# 列出
curl http://127.0.0.1:8000/books

# 部分更新
curl -X PATCH http://127.0.0.1:8000/books/1 \
  -H "Content-Type: application/json" -d '{"year":2009}'

# 刪除
curl -X DELETE http://127.0.0.1:8000/books/1
```

## 資料庫

透過環境變數 `DATABASE_URL` 切換，程式啟動時會自動建立資料表：

- **本地**：未設定 `DATABASE_URL` 時，預設用 SQLite（`sqlite:///./books.db`），檔案已被 gitignore 排除。
- **Render**：由 PostgreSQL 服務注入 `DATABASE_URL`（`render.yaml` 已設定）。程式會自動把 `postgres://` 前綴修正為 SQLAlchemy 需要的 `postgresql://`。

想在本地改用其他資料庫，設定環境變數即可，例如：

```bash
# PowerShell
$env:DATABASE_URL = "postgresql://user:pass@localhost:5432/books"
```

## 部署到 Render

專案已包含 [`render.yaml`](render.yaml)，用 Render 的 Blueprint 部署會同時建立 Web 服務與 PostgreSQL 資料庫，並自動把連線字串注入 `DATABASE_URL`：

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Database:** `books-db`（free 方案）→ 注入 `DATABASE_URL`

Render 會透過 `$PORT` 環境變數指定監聽的 port，因此部署時使用 `0.0.0.0` 而非 `127.0.0.1`。

## 專案結構

```text
.
├── main.py           # FastAPI 應用程式（Books CRUD）
├── requirements.txt  # Python 依賴
├── render.yaml       # Render 部署設定
└── README.md
```
