import asyncio
import os
import socket
from contextlib import suppress
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


TCP_HOST = os.getenv("CHAT_TCP_HOST", "127.0.0.1")
TCP_PORT = int(os.getenv("CHAT_TCP_PORT", "8084"))

WEB_DIR = Path(__file__).resolve().parent / "web"

app = FastAPI()
app.mount("/web", StaticFiles(directory=str(WEB_DIR)), name="web")


@app.get("/")
def index():
    return FileResponse(str(WEB_DIR / "index.html"))


def _tcp_readline(sock_: socket.socket) -> str | None:
    buf = bytearray()
    while True:
        try:
            b = sock_.recv(1)
        except OSError:
            return None
        if not b:
            return None
        if b == b"\n":
            break
        buf.extend(b)
        if len(buf) > 1024 * 1024:
            return ""
    return buf.decode("utf8", errors="replace").rstrip("\r")


async def _tcp_to_ws(tcp_sock: socket.socket, ws: WebSocket):
    while True:
        line = await asyncio.to_thread(_tcp_readline, tcp_sock)
        if line is None:
            break
        if line != "":
            await ws.send_text(line)


async def _ws_to_tcp(tcp_sock: socket.socket, ws: WebSocket):
    while True:
        msg = await ws.receive_text()
        tcp_sock.sendall((msg + "\n").encode("utf8"))


@app.websocket("/ws")
async def ws_bridge(ws: WebSocket):
    name = (ws.query_params.get("name") or "web").strip() or "web"
    await ws.accept()

    tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_sock.settimeout(10)
    try:
        tcp_sock.connect((TCP_HOST, TCP_PORT))
        tcp_sock.settimeout(None)
        tcp_sock.sendall(f"NAME:{name}\n".encode("utf8"))
    except Exception:
        with suppress(OSError):
            tcp_sock.close()
        await ws.close(code=1011)
        return

    tcp_task = asyncio.create_task(_tcp_to_ws(tcp_sock, ws))
    ws_task = asyncio.create_task(_ws_to_tcp(tcp_sock, ws))

    try:
        done, pending = await asyncio.wait(
            {tcp_task, ws_task}, return_when=asyncio.FIRST_COMPLETED
        )
        for t in pending:
            t.cancel()
        for t in done:
            with suppress(Exception):
                t.result()
    except WebSocketDisconnect:
        pass
    finally:
        with suppress(OSError):
            tcp_sock.close()
        with suppress(Exception):
            await ws.close()

import asyncio
import os
import socket
from contextlib import suppress
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


TCP_HOST = os.getenv("CHAT_TCP_HOST", "127.0.0.1")
TCP_PORT = int(os.getenv("CHAT_TCP_PORT", "8084"))

WEB_DIR = Path(__file__).resolve().parent / "web"

app = FastAPI()

if WEB_DIR.exists():
    app.mount("/web", StaticFiles(directory=str(WEB_DIR)), name="web")


@app.get("/")
def index():
    return FileResponse(str(WEB_DIR / "index.html"))


def _tcp_readline(sock: socket.socket) -> str | None:
    buf = bytearray()
    while True:
        try:
            b = sock.recv(1)
        except OSError:
            return None
        if not b:
            return None
        if b == b"\n":
            break
        buf.extend(b)
        if len(buf) > 1024 * 1024:
            return ""
    try:
        return buf.decode("utf8", errors="replace").rstrip("\r")
    except Exception:
        return ""


async def _tcp_to_ws(tcp_sock: socket.socket, ws: WebSocket):
    while True:
        line = await asyncio.to_thread(_tcp_readline, tcp_sock)
        if line is None:
            break
        if line != "":
            await ws.send_text(line)


async def _ws_to_tcp(tcp_sock: socket.socket, ws: WebSocket):
    while True:
        msg = await ws.receive_text()
        tcp_sock.sendall((msg + "\n").encode("utf8"))


@app.websocket("/ws")
async def ws_bridge(ws: WebSocket):
    name = (ws.query_params.get("name") or "web").strip()
    await ws.accept()

    tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_sock.settimeout(10)
    try:
        tcp_sock.connect((TCP_HOST, TCP_PORT))
        tcp_sock.settimeout(None)
        tcp_sock.sendall(f"NAME:{name}\n".encode("utf8"))
    except Exception:
        with suppress(OSError):
            tcp_sock.close()
        await ws.close(code=1011)
        return

    tcp_task = asyncio.create_task(_tcp_to_ws(tcp_sock, ws))
    ws_task = asyncio.create_task(_ws_to_tcp(tcp_sock, ws))

    try:
        done, pending = await asyncio.wait(
            {tcp_task, ws_task}, return_when=asyncio.FIRST_COMPLETED
        )
        for t in pending:
            t.cancel()
        for t in done:
            with suppress(Exception):
                t.result()
    except WebSocketDisconnect:
        pass
    finally:
        with suppress(OSError):
            tcp_sock.close()
        with suppress(Exception):
            await ws.close()
