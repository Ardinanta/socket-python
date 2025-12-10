import socket
import threading
import sys
from datetime import datetime

clients = {}       
client_ips = {}   
client_ports = {}   

# ===========================================
# HELPER FUNCTIONS
# ===========================================

def ts():
    """Mendapatkan timestamp saat ini"""
    return datetime.now().strftime("%H:%M:%S")


def format_msg(msg):
    """Format pesan dengan timestamp"""
    return f"[{ts()}] {msg}\n"


def broadcast(msg, exclude=None):
    """Kirim pesan ke semua client"""
    for username, sock in clients.items():
        if exclude and username == exclude:
            continue
        try:
            sock.send(format_msg(msg).encode())
        except:
            pass


def send_to(username, msg):
    """Kirim pesan ke client tertentu"""
    if username in clients:
        try:
            clients[username].send(format_msg(msg).encode())
        except:
            pass
    else:
        print(f"Client '{username}' tidak ditemukan.")


def list_clients():
    """Tampilkan daftar client yang online"""
    if not clients:
        return "Tidak ada client yang online."
    
    msg = f"\nTotal {len(clients)} client online:\n"
    for i, (u, _) in enumerate(clients.items(), 1):
        ip = client_ips.get(u, "Unknown")
        port = client_ports.get(u, "Unknown")
        msg += f"  {i}. {u} (IP: {ip}, Port: {port})\n"
    return msg


# ===========================================
# HELP TEXT
# ===========================================

HELP_CLIENT = """
╔════════════════════════════════════════════╗
║         COMMAND YANG TERSEDIA              ║
╠════════════════════════════════════════════╣
║ @username <pesan>  - Kirim pesan privat    ║
║ /name <nama baru>  - Ubah username         ║
║ /list              - Lihat user online     ║
║ /help              - Lihat command         ║
║ <pesan biasa>      - Broadcast ke semua    ║
╚════════════════════════════════════════════╝
"""

HELP_ADMIN = """
╔════════════════════════════════════════════╗
║       ADMIN SERVER COMMAND                 ║
╠════════════════════════════════════════════╣
║ /list                   - Lihat user online║
║ send <username> <msg>   - Kirim ke user    ║
║ broadcast <msg>         - Broadcast semua  ║
║ kick <username>         - Kick user        ║
║ shutdown/exit/stop      - Hentikan server  ║
║ /help                   - Bantuan          ║
╚════════════════════════════════════════════╝
"""

# ===========================================
# CLIENT HANDLER
# ===========================================

def handle_client(conn, addr):
    """Handle koneksi client"""
    ip = addr[0]
    port = addr[1]
    username = None
    
    try:
        # Terima dan validasi username
        data = conn.recv(1024).decode().strip()
        
        if not data.startswith("/setname "):
            conn.send("Format tidak valid!".encode())
            conn.close()
            return
        
        username = data.replace("/setname ", "").strip()
        
        # Validasi panjang username
        if not username or len(username) < 3 or len(username) > 15:
            conn.send("Username tidak valid (3-15 karakter)".encode())
            conn.close()
            return
        
        # Cek duplikat
        if username in clients:
            conn.send("Username sudah digunakan!".encode())
            conn.close()
            return
        
        # Simpan client
        clients[username] = conn
        client_ips[username] = ip
        client_ports[username] = port
        
        # Welcome message
        conn.send(f"Selamat datang {username}! Ketik /help untuk bantuan.".encode())
        print(f"[{ts()}] {username} terhubung dari {ip}")
        broadcast(f"{username} telah bergabung ke chat.", exclude=username)
        
        # Loop menerima pesan
        while True:
            data = conn.recv(1024).decode().strip()
            
            if not data:
                break
            
            # PRIVATE MESSAGE: @username pesan
            if data.startswith("@"):
                try:
                    parts = data.split(" ", 1)
                    target = parts[0][1:]
                    msg = parts[1] if len(parts) > 1 else ""
                    
                    if not msg:
                        conn.send("Format: @username pesan\n".encode())
                        continue
                    
                    if target == username:
                        conn.send("Tidak bisa kirim ke diri sendiri!\n".encode())
                        continue
                    
                    if target not in clients:
                        conn.send(f"User '{target}' tidak ditemukan!\n".encode())
                        continue
                    
                    send_to(target, f"[Private dari {username}]: {msg}")
                    conn.send(f"Pesan dikirim ke {target}\n".encode())
                    print(f"{username} → {target}: {msg}")
                    
                except Exception as e:
                    conn.send(f"Error: {str(e)}\n".encode())
            
            # GANTI NAMA: /name nama_baru
            elif data.startswith("/name "):
                new_name = data.replace("/name ", "").strip()
                
                if len(new_name) < 3 or len(new_name) > 15:
                    conn.send("Username harus 3-15 karakter!\n".encode())
                    continue
                
                if new_name in clients:
                    conn.send("Username sudah digunakan!\n".encode())
                    continue
                
                # Update data
                old_name = username
                old_port = client_ports.get(username)
                del clients[username]
                del client_ips[old_name]
                del client_ports[old_name]
                
                clients[new_name] = conn
                client_ips[new_name] = ip
                client_ports[new_name] = old_port
                username = new_name
                
                broadcast(f"{old_name} berganti nama menjadi {new_name}")
                conn.send(f"Nama diubah menjadi {new_name}\n".encode())
                print(f"{old_name} → {new_name}")
            
            # LIHAT USER: /list
            elif data == "/list":
                conn.send(list_clients().encode())
            
            # HELP: /help
            elif data == "/help":
                conn.send(HELP_CLIENT.encode())
            
            # BROADCAST: pesan biasa
            else:
                broadcast(f"{username}: {data}", exclude=username)
                conn.send(f"Pesan dikirim ke semua user\n".encode())
                print(f"[BROADCAST] {username}: {data}")
    
    except Exception as e:
        print(f"Error handling {username}: {e}")
    
    finally:
        # Cleanup saat disconnect
        if username and username in clients:
            del clients[username]
            del client_ips[username]
            if username in client_ports:
                del client_ports[username]
            broadcast(f"{username} telah keluar dari chat.")
            print(f"[{ts()}] {username} disconnect.")
        conn.close()
        
# ===========================================
# ADMIN CONSOLE
# ===========================================

def admin_console():
    """Console untuk admin server"""
    print("\n" + "=" * 50)
    print("ADMIN CONSOLE - Ketik /help untuk bantuan")
    print("=" * 50 + "\n")
    
    while True:
        try:
            cmd = input("Server> ").strip()
            
            if not cmd:
                continue
            
            # Lihat user online
            if cmd == "/list":
                print(list_clients())
            
            # Bantuan
            elif cmd == "/help":
                print(HELP_ADMIN)
            
            # Kirim ke user tertentu
            elif cmd.startswith("send "):
                try:
                    _, target, msg = cmd.split(" ", 2)
                    send_to(target, f"[SERVER]: {msg}")
                    print(f"Pesan dikirim ke {target}")
                except:
                    print("Format: send <username> <pesan>")
            
            # Broadcast ke semua
            elif cmd.startswith("broadcast "):
                msg = cmd.replace("broadcast ", "")
                broadcast(f"[SERVER ANNOUNCEMENT]: {msg}")
                print("Broadcast terkirim ke semua client")
            
            # Kick user
            elif cmd.startswith("kick "):
                target = cmd.replace("kick ", "").strip()
                
                if target in clients:
                    clients[target].send("Anda dikick oleh admin!".encode())
                    clients[target].close()
                    del clients[target]
                    del client_ips[target]
                    if target in client_ports:
                        del client_ports[target]
                    broadcast(f"{target} telah dikick oleh admin.")
                    print(f"{target} berhasil dikick")
                else:
                    print(f"User '{target}' tidak ditemukan")
            
            # Shutdown server
            elif cmd.lower() in ["shutdown", "exit", "stop"]:
                print("\nShutting down server...")
                broadcast("[SERVER]: Server sedang shutdown.")
                
                for u, sock in list(clients.items()):
                    try:
                        sock.close()
                    except:
                        pass
                    if u in client_ips:
                        del client_ips[u]
                
                clients.clear()
                print("Server stopped!")
                sys.exit(0)
            
            else:
                print("Command tidak dikenali. Ketik /help untuk bantuan")
        
        except KeyboardInterrupt:
            print("\nAdmin console dimatikan")
            break
        
        except Exception as e:
            print(f"Error: {e}")


# ===========================================
# MAIN SERVER
# ===========================================

def start_server():
    """Jalankan server"""
    
    # Buat socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", 5000))
    server.listen(10)
    
    print("\n" + "=" * 50)
    print("SERVER CHAT DIMULAI")
    print("=" * 50)
    print("Listening di port 5000...")
    print("Menunggu client...\n")
    
    # Jalankan admin console
    threading.Thread(target=admin_console, daemon=True).start()
    
    try:
        while True:
            conn, addr = server.accept()
            print(f"New connection dari {addr}")
            
            # Handle client di thread baru
            threading.Thread(
                target=handle_client, 
                args=(conn, addr), 
                daemon=True
            ).start()
    
    except KeyboardInterrupt:
        print("\nServer shutdown")
    
    finally:
        server.close()

# ===========================================
# ENTRY POINT
# ===========================================

if __name__ == "__main__":
    start_server()
