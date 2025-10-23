#!/usr/bin/env python3
"""
tcp_server_gui_compatible.py
Server TCP multi-client untuk menerima pesan dari client GUI (dengan nickname).
"""

import socket
import threading
import datetime

HOST = "127.0.0.1"
PORT = 65432

clients = []

def log(msg):
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{waktu}] {msg}")

def broadcast(sender_sock, message):
    """Kirim pesan ke semua client kecuali pengirim"""
    for client in clients:
        sock, addr = client
        if sock != sender_sock:
            try:
                sock.sendall((message + "\n").encode())
            except:
                log(f"[!] Gagal kirim ke {addr}")

def handle_client(conn, addr):
    log(f"[+] Koneksi dari {addr}")
    clients.append((conn, addr))

    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break
            message = data.decode().strip()
            log(f"[DATA] {addr}: {message}")

            if message.lower().endswith("/quit"):
                conn.sendall(b"Sampai jumpa!\n")
                break

            broadcast(conn, message)
    except Exception as e:
        log(f"[ERROR] {addr}: {e}")
    finally:
        log(f"[-] Koneksi terputus dari {addr}")
        clients.remove((conn, addr))
        conn.close()

def main():
    log(f"[i] Server dijalankan di {HOST}:{PORT}")
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen(5)
    log("[i] Menunggu koneksi client...")

    try:
        while True:
            conn, addr = server_sock.accept()
            log(f"[TCP] Client terhubung dari {addr}")
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        log("[!] Server dihentikan manual.")
    finally:
        server_sock.close()

if __name__ == "__main__":
    main()
