import socket
import threading


HOST = "127.0.0.1"
PORT = 8084

clients: dict[socket.socket, str] = {}
clients_lock = threading.Lock()


def _send_line(client_sock: socket.socket, message: str) -> bool:
    try:
        client_sock.sendall((message + "\n").encode("utf8"))
        return True
    except OSError:
        with clients_lock:
            clients.pop(client_sock, None)
        return False


def broadcast(message: str):
    dead: list[socket.socket] = []
    with clients_lock:
        for sock in list(clients.keys()):
            try:
                sock.sendall((message + "\n").encode("utf8"))
            except OSError:
                dead.append(sock)
        for sock in dead:
            clients.pop(sock, None)


def send_private(sender_sock: socket.socket, sender_name: str, target_name: str, body: str):
    with clients_lock:
        target_sock = next((s for s, n in clients.items() if n == target_name), None)

    if target_sock is None:
        _send_line(sender_sock, f"Khong tim thay nguoi dung: {target_name}")
        return

    sent = _send_line(target_sock, f"[Rieng] {sender_name}: {body}")
    if sent:
        _send_line(sender_sock, f"[Ban -> {target_name}] {body}")
    else:
        _send_line(sender_sock, f"Khong gui duoc toi {target_name}")


def list_users(sender_sock: socket.socket):
    with clients_lock:
        names = list(clients.values())
    if not names:
        _send_line(sender_sock, "Khong co nguoi dung nao dang online.")
        return
    _send_line(sender_sock, "Online: " + ", ".join(names))


def handle_client(client: socket.socket, addr):
    nickname = f"{addr[0]}:{addr[1]}"
    reader = None
    try:
        reader = client.makefile("r", encoding="utf8", newline="\n")
        first_line = reader.readline()
        if not first_line:
            return

        first_message = first_line.strip()
        if first_message.startswith("NAME:"):
            proposed = first_message[5:].strip()
            if proposed:
                nickname = proposed

        with clients_lock:
            clients[client] = nickname

        print(f"{nickname} connected from {addr}")
        _send_line(
            client,
            "Da ket noi. Dung /list de xem user, @ten noi_dung de nhan rieng, quit de thoat.",
        )
        broadcast(f"{nickname} da tham gia cuoc tro chuyen.")

        while True:
            line = reader.readline()
            if not line:
                break
            msg = line.strip()
            if not msg:
                continue

            lower = msg.lower()
            if lower == "quit":
                break
            if lower == "/list":
                list_users(client)
                continue

            if msg.startswith("@"):
                target_part, sep, body = msg[1:].partition(" ")
                target_name = target_part.strip()
                body = body.strip()
                if not sep or not target_name or not body:
                    _send_line(client, "Dung: @ten_client noi_dung")
                    continue
                send_private(client, nickname, target_name, body)
                continue

            print(f"{nickname}: {msg}")
            broadcast(f"{nickname}: {msg}")  # echo to everyone (including sender)
    except Exception as e:
        print(f"Client error {addr}: {e}")
    finally:
        with clients_lock:
            clients.pop(client, None)
        broadcast(f"{nickname} da roi cuoc tro chuyen.")
        if reader is not None:
            try:
                reader.close()
            except OSError:
                pass
        try:
            client.close()
        except OSError:
            pass


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(10)
    print(f"Server listening on {HOST}:{PORT}")

    try:
        while True:
            client, addr = s.accept()
            threading.Thread(target=handle_client, args=(client, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("Server stopping...")
    finally:
        with clients_lock:
            for sock in list(clients.keys()):
                try:
                    sock.close()
                except OSError:
                    pass
            clients.clear()
        try:
            s.close()
        except OSError:
            pass


if __name__ == "__main__":
    main()

import socket
import sys
import threading


clients = {}
clients_lock = threading.Lock()


def broadcast(message, sender=None):
    dead_sockets = []

    with clients_lock:
        for client_sock in clients:
            if sender is not None and client_sock is sender:
                continue
            try:
                client_sock.sendall((message + "\n").encode("utf8"))
            except OSError:
                dead_sockets.append(client_sock)

        for dead_sock in dead_sockets:
            clients.pop(dead_sock, None)


def send_to_client(client_sock, message):
    try:
        client_sock.sendall((message + "\n").encode("utf8"))
        return True
    except OSError:
        with clients_lock:
            clients.pop(client_sock, None)
        return False


def send_private(sender_sock, sender_name, target_name, body):
    with clients_lock:
        target_sock = None
        for sock, name in clients.items():
            if name == target_name:
                target_sock = sock
                break

    if target_sock is None:
        send_to_client(sender_sock, f"Khong tim thay nguoi dung: {target_name}")
        return

    sent = send_to_client(target_sock, f"[Rieng] {sender_name}: {body}")
    if sent:
        send_to_client(sender_sock, f"[Ban -> {target_name}] {body}")
    else:
        send_to_client(sender_sock, f"Khong gui duoc toi {target_name}")


def list_users(sender_sock):
    with clients_lock:
        names = list(clients.values())

    if not names:
        send_to_client(sender_sock, "Khong co nguoi dung nao dang online.")
        return

    send_to_client(sender_sock, "Online: " + ", ".join(names))


def handle_client(client, addr):
    nickname = f"{addr[0]}:{addr[1]}"
    reader = None

    try:
        reader = client.makefile("r", encoding="utf8", newline="\n")
        first_line = reader.readline()
        if not first_line:
            return

        first_message = first_line.strip()
        if first_message.startswith("NAME:"):
            proposed_name = first_message[5:].strip()
            if proposed_name:
                nickname = proposed_name

        with clients_lock:
            clients[client] = nickname

        print(f"{nickname} đã kết nối từ {addr}")
        send_to_client(client, "Da ket noi. Dung /list de xem user, @ten noi_dung de nhan rieng, quit de thoat.")
        broadcast(f"{nickname} đã tham gia cuộc trò chuyện.", sender=client)

        while True:
            line = reader.readline()
            if not line:
                break

            message = line.strip()
            if not message:
                continue

            if message.lower() == "quit":
                break

            if message.lower() == "/list":
                list_users(client)
                continue

            if message.startswith("@"):
                target_part, sep, body = message[1:].partition(" ")
                target_name = target_part.strip()
                body = body.strip()

                if not sep or not target_name or not body:
                    send_to_client(client, "Dung dung: @ten_client noi_dung")
                    continue

                send_private(client, nickname, target_name, body)
                continue

            print(f"{nickname}: {message}")
            # Broadcast cho tất cả (bao gồm cả người gửi) để client tự thấy tin nhắn của mình
            broadcast(f"{nickname}: {message}")
    except Exception as e:
        print(f"Lỗi với client {addr}: {e}")
    finally:
        with clients_lock:
            clients.pop(client, None)

        broadcast(f"{nickname} đã rời cuộc trò chuyện.", sender=client)
        if reader is not None:
            try:
                reader.close()
            except OSError:
                pass
        try:
            client.close()
        except OSError:
            pass
        print(f"Đã đóng kết nối với {nickname}")

def main():
    HOST = '127.0.0.1'  
    PORT = 8084        

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Cho phép tái sử dụng địa chỉ
        s.bind((HOST, PORT))
        s.listen(5)
        print(f"Server đang lắng nghe trên {HOST}:{PORT}")
    except OSError as e:
        print(f"Lỗi: Không thể khởi động server: {e}")
        sys.exit(1)

    try:
        while True:
            client, addr = s.accept()
            thread = threading.Thread(target=handle_client, args=(client, addr), daemon=True)
            thread.start()
    except KeyboardInterrupt:
        print("\nServer đang tắt...")
    except Exception as e:
        print(f"Lỗi: {e}")
    finally:
        with clients_lock:
            for client_sock in list(clients.keys()):
                try:
                    client_sock.close()
                except OSError:
                    pass
            clients.clear()

    s.close()

if __name__ == '__main__': 
    main()