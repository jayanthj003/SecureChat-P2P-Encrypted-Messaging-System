import os
import socket
import threading
import random
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# Retrieve prime number P and generator G from environment variables (default values if not set)
P = int(os.getenv('P', '23'))  # Default prime number
G = int(os.getenv('G', '5'))   # Default generator for Diffie-Hellman

def generate_private_key():
    """Generate a random private key for Diffie-Hellman exchange."""
    return random.randint(1, P - 1)

def compute_public_key(private_key):
    """Calculate the public key based on the private key."""
    return pow(G, private_key, P)

def compute_shared_secret(public_key, private_key):
    """Compute the shared secret using the received public key and our private key."""
    return pow(public_key, private_key, P)

def derive_aes_key(shared_secret):
    """Derive a 16-byte AES key from the shared secret."""
    random.seed(shared_secret)  # Use the shared secret as a seed
    return random.randbytes(16)  # Generate a 16-byte AES key

def encrypt_message(message, key):
    """Encrypt a message using AES with the given key."""
    cipher = AES.new(key, AES.MODE_ECB)
    encrypted_message = cipher.encrypt(pad(message.encode(), AES.block_size))  # AES encryption
    print(f"[Cipher]: {encrypted_message.hex()}")  # Display ciphertext in hexadecimal
    return encrypted_message

def decrypt_message(encrypted_message, key):
    """Decrypt a message using AES with the given key."""
    cipher = AES.new(key, AES.MODE_ECB)
    decrypted_message = unpad(cipher.decrypt(encrypted_message), AES.block_size).decode()  # AES decryption
    print(f"[Plain]: {decrypted_message}")  # Display plaintext
    return decrypted_message

def handle_p2p_connection(conn, chat_active, aes_key):
    """Handle a P2P connection: receive and decrypt messages."""
    chat_active[0] = True  # Mark chat as active
    try:
        while chat_active[0]:  # Keep listening as long as chat is active
            encrypted_message = conn.recv(1024)
            if not encrypted_message:
                break  # Connection closed, exit loop
            if encrypted_message == b"EOM":
                print("\n[Notification] Peer ended the chat")
                chat_active[0] = False
                break  # End chat if the peer sends "EOM"
            decrypted_message = decrypt_message(encrypted_message, aes_key)
            print(f"\n[Received]: {decrypted_message}")
    finally:
        conn.close()  # Close the connection once done
        chat_active[0] = False
        print("\nReturning to main menu...")

def connect_to_peer(peer_id, peer_ip, peer_port, chat_active, aes_key):
    """Connect to a peer, encrypt and send messages."""
    try:
        # Establish connection to the peer
        peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        peer_socket.connect((peer_ip, int(peer_port)))
        print(f"Connected to {peer_id}")
        chat_active[0] = True  # Set chat status to active

        # Start a thread to handle receiving messages from the peer
        threading.Thread(target=receive_messages, args=(peer_socket, chat_active, aes_key)).start()

        while chat_active[0]:  # Continue sending messages as long as chat is active
            message = input("[Send]: ")
            encrypted_message = encrypt_message(message, aes_key)
            peer_socket.send(encrypted_message)
            print(f"[Send]: {message}")  # Show the sent message

            if message == "EOM":  # End the chat if the message is "EOM"
                chat_active[0] = False
                break

    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        peer_socket.close()  # Close the connection once done
        print("\nReturning to main menu...")

def receive_messages(peer_socket, chat_active, aes_key):
    """Receive and decrypt messages from the peer in a separate thread."""
    while chat_active[0]:
        try:
            encrypted_message = peer_socket.recv(1024)
            if not encrypted_message:
                break  # If no message received, exit loop
            if encrypted_message == b"EOM":
                print("\n[Notification] Peer ended the chat")
                chat_active[0] = False
                break  # End chat if the peer sends "EOM"
            decrypted_message = decrypt_message(encrypted_message, aes_key)
            print(f"\n[Received]: {decrypted_message}")
        except:
            break  # If an error occurs, exit the loop

def perform_diffie_hellman_key_exchange(conn):
    """Perform the Diffie-Hellman key exchange with the peer."""
    # Step 1: Generate private key and compute public key
    private_key = generate_private_key()
    public_key = compute_public_key(private_key)

    # Step 2: Send public key to the peer
    conn.send(str(public_key).encode())
    print(f"[Send]: Public Key = {public_key}")

    # Step 3: Receive the peer's public key
    peer_public_key_data = conn.recv(1024)
    if not peer_public_key_data:
        print("Error: Peer public key not received properly")
        return None

    try:
        # Decode peer's public key and convert to integer
        peer_public_key_str = peer_public_key_data.decode('utf-8')
        peer_public_key = int(peer_public_key_str)
        print(f"[Received]: Peer's Public Key = {peer_public_key}")
    except ValueError:
        print(f"Invalid peer public key received: {peer_public_key_data}")
        return None

    # Step 4: Compute the shared secret using the peer's public key and our private key
    shared_secret = compute_shared_secret(peer_public_key, private_key)
    print(f"[Computed]: Shared Secret = {shared_secret}")

    # Step 5: Derive an AES key from the shared secret
    aes_key = derive_aes_key(shared_secret)
    print(f"[Derived]: AES Key = {aes_key.hex()}")

    return aes_key

def start_p2p_listener(p2p_port, running, chat_active):
    """Start the P2P listener to accept incoming connections from peers."""
    p2p_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    p2p_socket.bind(('0.0.0.0', p2p_port))
    p2p_socket.listen(1)  # Listen for 1 incoming connection
    print(f"P2P listener started on port {p2p_port}")

    while running[0]:
        try:
            conn, addr = p2p_socket.accept()  # Accept an incoming connection
            print(f"Connection established with {addr}")
            aes_key = perform_diffie_hellman_key_exchange(conn)  # Perform Diffie-Hellman
            if aes_key:
                threading.Thread(target=handle_p2p_connection, args=(conn, chat_active, aes_key)).start()  # Start handling the connection
        except OSError:
            break  # Break if there's a socket error

def main():
    """Main function to initiate the server-client communication and handle user commands."""
    server_host = 'localhost'
    server_port = 10007
    user_id = input("Enter your user ID: ")
    p2p_port = int(input("Enter your P2P port: "))

    # Connect to the server to register the user
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.connect((server_host, server_port))
    server_socket.send(f"{user_id}:{p2p_port}".encode())

    running = [True]
    chat_active = [False]

    # Start a P2P listener to accept incoming peer connections
    threading.Thread(target=start_p2p_listener, args=(p2p_port, running, chat_active)).start()

    # Main command loop: LIST users or CONNECT to a peer
    while running[0]:
        command = input("\nEnter command (LIST/CONNECT): ").upper()

        if command == "LIST":
            # Request and display the list of connected users from the server
            server_socket.send("GET_USERS".encode())
            users = server_socket.recv(1024).decode().split('\n')
            print("Connected users:")
            for user in users:
                print(user)
        elif command == "CONNECT":
            # Ask for the peer ID to connect to
            peer_id = input("Enter peer ID to connect: ")
            server_socket.send("GET_USERS".encode())  # Get list of users again
            users = server_socket.recv(1024).decode().split('\n')
            peer_info = next((u for u in users if u.startswith(peer_id)), None)

            if peer_info:
                # Extract peer's IP and port from the list and connect
                parts = peer_info.split(':')
                peer_ip, peer_port = parts[1], parts[2]
                peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                peer_socket.connect((peer_ip, int(peer_port)))
                aes_key = perform_diffie_hellman_key_exchange(peer_socket)  # Exchange Diffie-Hellman keys
                if aes_key:
                    connect_to_peer(peer_id, peer_ip, peer_port, chat_active, aes_key)  # Start chatting
            else:
                print("Peer not found")
        else:
            print("Invalid command. Please enter LIST or CONNECT.")

if __name__ == "__main__":
    main()
