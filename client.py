import socket
import threading
from datetime import datetime

username = None
sock = None

def print_msg(msg):
    """Print pesan dengan format yang rapi"""
    print(f"\n{msg}")
    print(f"[{username}]: ", end="", flush=True)

def receive(sock):
    """Thread untuk menerima pesan dari server"""
    while True:
        try:
            data = sock.recv(1024).decode()
            if not data:
                print("\nKoneksi terputus dari server.")
                break
            print_msg(data)
        except Exception as e:
            print(f"\nError: {e}")
            break

def show_commands():
    """Tampilkan command yang tersedia"""
    commands = """
╔════════════════════════════════════════════╗
║         COMMAND YANG TERSEDIA              ║
╠════════════════════════════════════════════╣
║ @username <pesan>  - Kirim pesan privat    ║
║ /name <nama baru>  - Ubah username         ║
║ /help              - Lihat command         ║
║ /list              - Lihat user online     ║
║ /exit              - Keluar                ║
║ <pesan biasa>      - Broadcast ke semua    ║
╚════════════════════════════════════════════╝
    """
    print_msg(commands)

def main():
    global username, sock
    
    print("╔═════════════════════════════╗")
    print("║    APLIKASI CHAT CLIENT     ║")
    print("╚═════════════════════════════╝")
    
    # Input server IP
    while True:
        server_ip = input("Masukkan IP Server: ").strip()
        if not server_ip:
            server_ip = "localhost"
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((server_ip, 5000))
            print(f"Terhubung ke server {server_ip}:5000")
            break
        except Exception as e:
            print(f"Gagal terhubung: {e}")
            sock.close()
    
    # Input username saat pertama kali
    while True:
        username = input("Masukkan username (3-15 karakter): ").strip()
        if 3 <= len(username) <= 15 and username.replace("_", "").isalnum():
            break
        print("Username harus 3-15 karakter alphanumeric!")
    
    # Kirim username ke server
    sock.send(f"/setname {username}".encode())
    response = sock.recv(1024).decode()
    print(f"{response}")
    
    # Start listener thread
    threading.Thread(target=receive, args=(sock,), daemon=True).start()
    
    print(f"\n[{username}]: ", end="", flush=True)
    
    # Main loop untuk mengirim pesan
    while True:
        try:
            msg = input()
            
            if not msg.strip():
                print(f"[{username}]: ", end="", flush=True)
                continue
            
            # Cek command
            if msg == "/help":
                show_commands()
                print(f"[{username}]: ", end="", flush=True)
                continue
            elif msg == "/exit":
                print("Bye!")
                sock.close()
                break
            elif msg == "/list":
                sock.send("/list".encode())
                continue
            elif msg.startswith("@"):
                # Format: @username pesan
                sock.send(msg.encode())
            elif msg.startswith("/name "):
                # Format: /name username_baru
                new_name = msg.replace("/name ", "").strip()
                sock.send(msg.encode())
                # Update username lokal
                username = new_name
            else:
                # Broadcast message
                sock.send(msg.encode())
            
            print(f"[{username}]: ", end="", flush=True)
        except KeyboardInterrupt:
            print("\n\nTerima kasih telah menggunakan aplikasi ini!")
            sock.close()
            break
        except Exception as e:
            print(f"\nError: {e}")
            break

if __name__ == "__main__":
    main()
