import os
import socket
import threading
import random
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# Read p and g from environment variables
P = int(os.getenv('P', '23'))  # Default prime number
G = int(os.getenv('G', '5'))   # Default generator

def generate_private_key():
    """Generate a private key (a random number between 1 and P-1)."""
    return random.randint(1, P-1)

def compute_public_key(private_key):
    """Compute the public key using the formula: public_key = (G^private_key) % P."""
    return pow(G, private_key, P)

def compute_shared_secret(public_key, private_key):
    """Compute the shared secret using the formula: shared_secret = (public_key^private_key) % P."""
    return pow(public_key, private_key, P)

def derive_aes_key(shared_secret):
    """Derive a 16-byte AES key from the shared secret."""
    # Use the shared secret as a seed for random number generation
    random.seed(shared_secret)
    # Generate a 16-byte key for AES-128
    return random.randbytes(16)

def encrypt_message(message, key):
    """Encrypt a message using AES."""
    cipher = AES.new(key, AES.MODE_ECB)
    encrypted_message = cipher.encrypt(pad(message.encode(), AES.block_size))
    return encrypted_message

def decrypt_message(encrypted_message, key):
    """Decrypt a message using AES."""
    cipher = AES.new(key, AES.MODE_ECB)
    decrypted_message = unpad(cipher.decrypt(encrypted_message), AES.block_size)
    return decrypted_message.decode()

def handle_p2p_connection(conn, chat_active, aes_key):
    """Handle incoming P2P connections and messages."""
    chat_active[0] = True
    try:
        while chat_active[0]:
            encrypted_message = conn.recv(1024)
            if not encrypted_message:
                break
            if encrypted_message == b"EOM":
                print("\n[Notification] Peer ended the chat")
                chat_active[0] = False
                break
            decrypted_message = decrypt_message(encrypted_message, aes_key)
            print(f"\n[Received]: {decrypted_message}")
    finally:
        conn.close()
        chat_active[0] = False
        print("\nReturning to main menu...")

def connect_to_peer(peer_id, peer_ip, peer_port, chat_active, aes_key):
    """Connect to a peer and exchange messages."""
    try:
        peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        peer_socket.connect((peer_ip, int(peer_port)))
        print(f"Connected to {peer_id}")
        chat_active[0] = True

        threading.Thread(target=receive_messages, args=(peer_socket, chat_active, aes_key)).start()

        while chat_active[0]:
            message = input("[Send]: ")
            encrypted_message = encrypt_message(message, aes_key)
            peer_socket.send(encrypted_message)
            print(f"[Send]: {message}")

            if message == "EOM":
                chat_active[0] = False
                break

    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        peer_socket.close()
        print("\nReturning to main menu...")

def receive_messages(peer_socket, chat_active, aes_key):
    """Receive and decrypt messages from the peer."""
    while chat_active[0]:
        try:
            encrypted_message = peer_socket.recv(1024)
            if not encrypted_message:
                break
            if encrypted_message == b"EOM":
                print("\n[Notification] Peer ended the chat")
                chat_active[0] = False
                break
            decrypted_message = decrypt_message(encrypted_message, aes_key)
            print(f"\n[Received]: {decrypted_message}")
        except:
            break

def perform_diffie_hellman_key_exchange(conn):
    """Perform the Diffie-Hellman key exchange over the connection."""
    # Generate private key and compute public key
    private_key = generate_private_key()
    public_key = compute_public_key(private_key)

    # Send public key to the peer
    conn.send(str(public_key).encode())
    print(f"[Send]: Public Key = {public_key}")

    # Receive peer's public key
    peer_public_key = int(conn.recv(1024).decode())
    print(f"[Received]: Peer's Public Key = {peer_public_key}")

    # Compute shared secret
    shared_secret = compute_shared_secret(peer_public_key, private_key)
    print(f"[Computed]: Shared Secret = {shared_secret}")

    # Derive AES key from shared secret
    aes_key = derive_aes_key(shared_secret)
    print(f"[Derived]: AES Key = {aes_key.hex()}")

    return aes_key

def start_p2p_listener(p2p_port, running, chat_active):
    """Start a P2P listener to accept incoming connections."""
    p2p_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    p2p_socket.bind(('127.0.0.1', p2p_port))
    p2p_socket.listen(1)
    print(f"P2P listener started on port {p2p_port}")

    while running[0]:
        try:
            conn, addr = p2p_socket.accept()
            print(f"Connection established with {addr}")
            aes_key = perform_diffie_hellman_key_exchange(conn)
            threading.Thread(target=handle_p2p_connection, args=(conn, chat_active, aes_key)).start()
        except OSError:
            break

def main():
    server_host = '127.0.0.1'
    server_port = 10007
    user_id = input("Enter your user ID: ")
    p2p_port = int(input("Enter your P2P port: "))

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.connect((server_host, server_port))
    server_socket.send(f"{user_id}:{p2p_port}".encode())

    running = [True]
    chat_active = [False]

    threading.Thread(target=start_p2p_listener, args=(p2p_port, running, chat_active)).start()

    while running[0]:
        command = input("\nEnter command (LIST/CONNECT): ").upper()

        if command == "LIST":
            server_socket.send("GET_USERS".encode())
            users = server_socket.recv(1024).decode().split('\n')
            print("Connected users:")
            for user in users:
                print(user)
        elif command == "CONNECT":
            peer_id = input("Enter peer ID to connect: ")
            server_socket.send("GET_USERS".encode())
            users = server_socket.recv(1024).decode().split('\n')
            peer_info = next((u for u in users if u.startswith(peer_id)), None)

            if peer_info:
                parts = peer_info.split(':')
                peer_ip, peer_port = parts[1], parts[2]
                peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                peer_socket.connect((peer_ip, int(peer_port)))
                aes_key = perform_diffie_hellman_key_exchange(peer_socket)
                connect_to_peer(peer_id, peer_ip, peer_port, chat_active, aes_key)
            else:
                print("Peer not found")
        else:
            print("Invalid command. Please enter LIST or CONNECT.")

if __name__ == "__main__":
    main()