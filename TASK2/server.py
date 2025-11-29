import socket
import threading

clients = {}
lock = threading.Lock()

def handle_client(conn, addr):
    data = conn.recv(1024).decode().strip()
    
    if ':' in data:
        user_id, p2p_port = data.split(':', 1)
    else:
        user_id = data
        p2p_port = None
    
    with lock:
        clients[user_id] = (addr[0], p2p_port)
    
    print(f"New user connected: {user_id} from {addr[0]}:{p2p_port}")
    
    while True:
        data = conn.recv(1024).decode()
        if not data:
            break
        if data == "GET_USERS":
            user_list = "\n".join([f"{uid}:{ip}:{port}" for uid, (ip, port) in clients.items()])
            conn.send(user_list.encode())
    
    with lock:
        del clients[user_id]
    conn.close()
    print(f"User disconnected: {user_id}")

def start_server(host='172.21.132.194', port=10001):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((host, port))
    server_socket.listen()
    print(f"Server listening on {host}:{port}")
    
    while True:
        conn, addr = server_socket.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()

if __name__ == "__main__":
    start_server()
