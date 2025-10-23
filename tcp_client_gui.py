#!/usr/bin/env python3
"""
tcp_client_gui.py
Client TCP dengan GUI berbasis Tkinter:
- Input nickname, IP server, dan port
- Log lengkap dengan tanggal dan waktu
- Komunikasi teks dua arah
"""

import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
import datetime

class TCPClientGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TCP Client GUI")

        self.sock = None
        self.nickname = ""

        # Kolom input (berbaris ke bawah)
        tk.Label(root, text="Nickname:").pack(anchor='w', padx=10, pady=(10, 0))
        self.entry_nick = tk.Entry(root, width=40)
        self.entry_nick.pack(padx=10)

        tk.Label(root, text="IP Server:").pack(anchor='w', padx=10, pady=(10, 0))
        self.entry_ip = tk.Entry(root, width=40)
        self.entry_ip.insert(0, "127.0.0.1")
        self.entry_ip.pack(padx=10)

        tk.Label(root, text="Port Server:").pack(anchor='w', padx=10, pady=(10, 0))
        self.entry_port = tk.Entry(root, width=40)
        self.entry_port.insert(0, "65432")
        self.entry_port.pack(padx=10)

        self.btn_connect = tk.Button(root, text="Connect", command=self.connect_to_server)
        self.btn_connect.pack(pady=(10, 5))

        # Area log chat
        self.chat_area = scrolledtext.ScrolledText(root, state='disabled', width=70, height=20)
        self.chat_area.pack(padx=10, pady=10)

        # Kolom input pesan
        self.entry_msg = tk.Entry(root, width=60)
        self.entry_msg.pack(side=tk.LEFT, padx=10, pady=(0, 10))
        self.entry_msg.bind("<Return>", lambda event: self.send_message())

        self.btn_send = tk.Button(root, text="Send", command=self.send_message, state=tk.DISABLED)
        self.btn_send.pack(side=tk.LEFT, padx=5, pady=(0, 10))

        self.btn_quit = tk.Button(root, text="Quit", command=self.quit_connection, state=tk.DISABLED)
        self.btn_quit.pack(side=tk.LEFT, pady=(0, 10))

    def log(self, msg):
        waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.chat_area.config(state='normal')
        self.chat_area.insert(tk.END, f"[{waktu}] {msg}\n")
        self.chat_area.see(tk.END)
        self.chat_area.config(state='disabled')

    def connect_to_server(self):
        self.nickname = self.entry_nick.get().strip()
        if not self.nickname:
            messagebox.showwarning("Input Error", "Nickname tidak boleh kosong.")
            return

        ip = self.entry_ip.get().strip()
        port_str = self.entry_port.get().strip()

        if not port_str.isdigit():
            messagebox.showwarning("Input Error", "Port harus angka.")
            return

        port = int(port_str)

        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((ip, port))
            local_ip, local_port = self.sock.getsockname()
            self.log(f"[TCP] Terhubung ke server {ip}:{port} dari port lokal {local_port}")

            self.btn_send.config(state=tk.NORMAL)
            self.btn_quit.config(state=tk.NORMAL)
            self.btn_connect.config(state=tk.DISABLED)

            # Jalankan thread penerima
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))
            self.log("[!] Gagal terhubung ke server.")

    def receive_messages(self):
        while True:
            try:
                data = self.sock.recv(1024) # pyright: ignore[reportOptionalMemberAccess]
                if not data:
                    self.log("[!] Koneksi dengan server terputus.")
                    break
                pesan = data.decode().strip()
                self.log(f"Server: {pesan}")
            except:
                self.log("[!] Error dalam menerima data.")
                break

    def send_message(self):
        msg = self.entry_msg.get().strip()
        if not msg or not self.sock:
            return
        try:
            full_msg = f"{self.nickname}: {msg}"
            self.sock.sendall((full_msg + "\n").encode())
            self.log(f"{self.nickname}: {msg}")
            self.entry_msg.delete(0, tk.END)

            if msg.lower() == "/quit":
                self.quit_connection()
        except Exception as e:
            self.log(f"[!] Gagal mengirim pesan: {e}")

    def quit_connection(self):
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
            self.sock = None
        self.log("[i] Koneksi ditutup.")
        self.btn_send.config(state=tk.DISABLED)
        self.btn_quit.config(state=tk.DISABLED)
        self.btn_connect.config(state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = TCPClientGUI(root)
    root.mainloop()
