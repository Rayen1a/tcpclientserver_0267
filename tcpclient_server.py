import socket
import threading
import time
import sys

HOST = '127.0.0.1'
PORT = 65437

# Global flag untuk menghentikan program
program_running = True

def run_server():
    global program_running
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
            server_socket.bind((HOST, PORT))
            server_socket.listen(1)
            print("[SERVER] Menunggu koneksi...")
            
            # Client akan connect dari thread lain
            conn, addr = server_socket.accept()
            with conn:
                print(f"[SERVER] Terhubung dengan {addr}")
                while program_running:
                    try:
                        data = conn.recv(1024)
                        if not data:
                            break
                        message = data.decode()
                        if message.lower() == "exit":
                            print("[SERVER] Client meminta keluar")
                            conn.sendall(b"exit")
                            break
                        print(f"[SERVER] Menerima: {message}")
                        conn.sendall(b"Pesan diterima server!")
                    except:
                        break
    except Exception as e:
        print(f"[SERVER] Error: {e}")

def run_client():
    global program_running
    time.sleep(0.5)  # Tunggu server siap
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.connect((HOST, PORT))
            print("[CLIENT] Terhubung ke server!")
            print("[CLIENT] Ketik 'exit' untuk keluar")
            print("-" * 40)
            
            # Thread untuk menerima pesan dari server
            def receive_messages():
                while program_running:
                    try:
                        data = client_socket.recv(1024)
                        if not data:
                            break
                        msg = data.decode()
                        if msg.lower() == "exit":
                            print("\n[CLIENT] Server menutup koneksi")
                            break
                        print(f"\n[CLIENT] Dari server: {msg}")
                        print(">> ", end="", flush=True)
                    except:
                        break
            
            receiver_thread = threading.Thread(target=receive_messages, daemon=True)
            receiver_thread.start()
            
            # Loop untuk mengirim pesan
            while program_running:
                msg = input(">> ")
                if msg.lower() == "exit":
                    client_socket.sendall(b"exit")
                    program_running = False
                    break
                client_socket.sendall(msg.encode())
                
    except ConnectionRefusedError:
        print("[CLIENT] Gagal konek ke server!")
        program_running = False

if __name__ == "__main__":
   # Jalankan server di thread terpisah
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Jalankan client di thread utama
    run_client()
    
    print("\nProgram selesai!")