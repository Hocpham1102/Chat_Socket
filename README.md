# Chat Socket (from scratch)

## 1) Chạy chat console (client1 ↔ server ↔ client2)

Mở **3** terminal trong thư mục project.

### Terminal A: server

> Nếu máy bạn hay lỗi Unicode khi in tiếng Việt, dùng dòng `PYTHONIOENCODING`.

```powershell
$env:PYTHONIOENCODING='utf-8'; python server1.py
```

### Terminal B: client1

```powershell
python client1.py
```

### Terminal C: client2

```powershell
python client2.py
```

Lệnh:
- `/list`
- `@client2 noi_dung` hoặc `@client1 noi_dung`
- `quit`

## 2) Chạy Web UI (browser) chat chung với console

### Cài dependencies

```powershell
pip install -r requirements.txt
```

### Chạy bridge

```powershell
python -m uvicorn ws_bridge:app --host 127.0.0.1 --port 8000
```

Mở browser: `http://127.0.0.1:8000/`

## Tuỳ biến TCP host/port (bridge)

Bridge đọc env var:
- `CHAT_TCP_HOST` (mặc định `127.0.0.1`)
- `CHAT_TCP_PORT` (mặc định `8084`)

# Chat_Socket (TCP) + Web UI

Repo này có:
- `server1.py`: TCP chat server (nhiều client), hỗ trợ `/list`, nhắn riêng `@ten ...`, và `quit`.
- `ws_bridge.py`: WebSocket/HTTP bridge để browser chat được với TCP server.
- `web/`: giao diện web (1 màn hình chat).

## Cách chạy (Windows)

### 1) Chạy TCP server

```bash
python server1.py
```

Mặc định server lắng nghe `127.0.0.1:8084`.

### 2) Chạy Web UI bridge

Cài dependencies:

```bash
pip install -r requirements.txt
```

Chạy bridge:

```bash
python -m uvicorn ws_bridge:app --host 127.0.0.1 --port 8000
```

Mở browser:
- `http://127.0.0.1:8000/`

### 3) Chat

- Nhập `Name` rồi **Connect**
- Gửi tin nhắn bình thường
- Lệnh:
  - `/list` xem user online
  - `@ten_client noi_dung` để nhắn riêng
  - `quit` để thoát

## Tuỳ biến TCP host/port (bridge)

Bridge đọc env var:
- `CHAT_TCP_HOST` (mặc định `127.0.0.1`)
- `CHAT_TCP_PORT` (mặc định `8084`)
