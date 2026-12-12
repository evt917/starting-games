import socket
import threading
import tkinter as tk
import sys
import time
import os

clients = {}
chat_open = False
lock = threading.Lock()
host_ip = None
host_conn = None

def broadcast(msg):
    with lock:
        dead = []
        for c in list(clients.keys()):
            try:
                c.send(msg.encode())
            except:
                dead.append(c)
        for d in dead:
            try:
                d.close()
            except:
                pass
            if d in clients:
                del clients[d]

def handle_client(conn, addr):
    global chat_open, host_conn
    try:
        username = conn.recv(1024).decode().strip()
        if not username:
            conn.close()
            return
        with lock:
            clients[conn] = username
            # mark host connection if this client connected from the host IP or localhost
            if host_ip and addr[0] in (host_ip, "127.0.0.1", "::1"):
                host_conn = conn
        # Notify host side (host GUI will show joined users even before chat opens)
        if chat_open:
            broadcast(f"[SERVER] {username} joined the chat")
        else:
            try:
                conn.send("[SERVER] Waiting for host to start the chat...\n".encode())
            except:
                pass
        while True:
            data = conn.recv(1024)
            if not data:
                break
            msg = data.decode().strip()
            if not msg:
                continue

            # NEW: host ends chat (only allow the host connection to end the chat)
            if msg == "CHAT_ENDED":
                if conn is host_conn:
                    broadcast("CHAT_ENDED")
                    time.sleep(0.2)
                    for c in list(clients.keys()):
                        try:
                            c.close()
                        except:
                            pass
                    os._exit(0)
                else:
                    try:
                        conn.send("[SERVER] Only the host can end the chat.\n".encode())
                    except:
                        pass
                    continue

            if not chat_open:
                try:
                    conn.send("[SERVER] Chat not open yet.\n".encode())
                except:
                    break
                continue
            broadcast(f"{username}: {msg}")
    except:
        pass
    finally:
        with lock:
            if conn in clients:
                del clients[conn]
            if conn is host_conn:
                host_conn = None
        try:
            conn.close()
        except:
            pass

def server_loop():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 5050))
    s.listen()
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

def start_server_background():
    global host_ip
    # record host IP so the server can recognize the host connection
    try:
        host_ip = socket.gethostbyname(socket.gethostname())
    except:
        host_ip = None
    threading.Thread(target=server_loop, daemon=True).start()

def open_chat():
    global chat_open
    if not chat_open:
        chat_open = True
        broadcast("[SERVER] Chat is now open!\n")

class ChatClient:
    def __init__(self, ip, is_host=False):
        self.sock = socket.socket()
        self.sock.connect((ip,443))
        self.is_host = is_host
        self.root = tk.Tk()
        self.root.title("Chat")
        self.username = tk.StringVar()
        self.build_username()
        self.root.mainloop()

    def build_username(self):
        f = tk.Frame(self.root)
        f.pack(padx=20, pady=20)
        tk.Label(f, text="Username:").pack()
        e = tk.Entry(f, textvariable=self.username)
        e.pack()
        e.focus_set()
        tk.Button(f, text="Join", command=self.send_username).pack(pady=10)

    def send_username(self):
        u = self.username.get().strip()
        if not u:
            return
        self.sock.send(u.encode())
        self.build_chat()
        threading.Thread(target=self.listen, daemon=True).start()

    def build_chat(self):
        for w in self.root.winfo_children():
            w.destroy()
        top = tk.Frame(self.root)
        top.pack(fill="x", padx=10, pady=5)
        if self.is_host:
            tk.Button(top, text="Start Chat", command=open_chat).pack(side="left")
            tk.Button(top, text="End Chat", command=self.end_chat).pack(side="left")
        
        if self.is_host:
            users_frame = tk.Frame(self.root)
            users_frame.pack(fill="x", padx=10, pady=(5,0))
            tk.Label(users_frame, text="Joined users:").pack(anchor="w")
            self.user_list = tk.Listbox(users_frame, height=5)
            self.user_list.pack(fill="x")
        
            self.root.after(500, self.refresh_user_list)

        self.chat = tk.Text(self.root, height=20, width=50, state="disabled")
        self.chat.pack(padx=10, pady=10)
        self.msg = tk.StringVar()
        e = tk.Entry(self.root, textvariable=self.msg)
        e.pack(fill="x", padx=10)
        e.bind("<Return>", lambda x: self.send_msg())
        tk.Button(self.root, text="Send", command=self.send_msg).pack(pady=5)

    def refresh_user_list(self):
        if not self.is_host:
            return
        try:
            with lock:
                names = list(clients.values())
        except:
            names = []
        try:
            self.user_list.delete(0, "end")
            for n in names:
                self.user_list.insert("end", n)
        except:
            pass
        try:
            self.root.after(500, self.refresh_user_list)
        except:
            pass
    def end_chat(self):
        try:
            self.sock.send("The host has ended the chat.".encode())
        except:
            pass
        self.root.destroy()
        sys.exit(0)

    def send_msg(self):
        m = self.msg.get().strip()
        if not m:
            return
        try:
            self.sock.send(m.encode())
        except:
            pass
        self.msg.set("")

    def listen(self):
        while True:
            try:
                d = self.sock.recv(1024)
                if not d:
                    self.add("chat ended")
                    break
                msg = d.decode().strip()
                if msg == "CHAT_ENDED":
                    self.add("chat ended")
                    self.root.destroy()
                    sys.exit(0)
                self.add(msg)
            except:
                self.add("chat ended")
                break

    def add(self, msg):
        self.chat.config(state="normal")
        self.chat.insert("end", msg if msg.endswith("\n") else msg + "\n")
        self.chat.config(state="disabled")
        self.chat.see("end")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage:")
        print("python chat.py host")
        print("python chat.py client <ip>")
        sys.exit()

    mode = sys.argv[1]

    if mode == "host":
        start_server_background()
        ChatClient(socket.gethostbyname(socket.gethostname()), True)

    elif mode == "client":
        if len(sys.argv) < 3:
            print("usage: python chat.py client <ip>")
            sys.exit()
        ChatClient(sys.argv[2], False)

    else:
        print("unknown mode")


