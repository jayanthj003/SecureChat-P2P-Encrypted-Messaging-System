import select
import socket
import threading

# Function to get a free port for Peer-to-Peer (P2P) communication
def get_free_port():
    """Returns a free port number on the local machine."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))  # Bind to an unused port
        return s.getsockname()[1]  # Return the free port number

# Function to connect to the server
def connect_to_server(server_host, server_port, user_id, p2p_port):
    """Connects to the server and sends the user's ID and P2P port."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.connect((server_host, server_port))  # Connect to the server
    server_socket.send(f"{user_id}:{p2p_port}".encode())  # Send user ID and P2P port
    return server_socket

# Function to retrieve the list of connected users from the server
def get_user_list(server_socket):
    """Requests the list of connected users from the server."""
    server_socket.send("GET_USERS".encode())  # Send request to get users
    return server_socket.recv(1024).decode().split('\n')  # Return the list of users

# Function to start a P2P listener that listens for incoming peer connections
def start_p2p_listener(p2p_port, running, chat_active):
    """Starts the P2P listener to accept incoming peer connections on the specified port."""
    p2p_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    p2p_socket.bind(('172.21.135.73', p2p_port))  # Bind to the given port on all available interfaces
    p2p_socket.listen(1)  # Listen for incoming connections
    print(f"P2P listener started on port {p2p_port}")

    while running[0]:  # Keep running while the flag is True
        try:
            conn, addr = p2p_socket.accept()  # Accept an incoming connection
            threading.Thread(target=handle_p2p_connection, args=(conn, chat_active)).start()  # Handle the connection in a new thread
        except OSError:  # Handle errors like socket issues
            break

# Function to handle the P2P communication after the connection is established
def handle_p2p_connection(conn, chat_active):
    """Handles incoming P2P messages and controls the chat flow."""
    chat_active[0] = True  # Indicate that the chat is active
    try:
        while chat_active[0]:  # While the chat is still active
            data = conn.recv(1024).decode()  # Receive a message from the peer
            if not data:  # If there's no data, the connection is closed
                break
            if data == "EOM":  # If the message is "EOM", the peer ended the chat
                print("\n[Notification] Peer ended the chat")
                chat_active[0] = False
                break
            print(f"\n[Received]: {data}")  # Print the received message
    finally:
        conn.close()  # Close the connection
        chat_active[0] = False  # Mark chat as inactive
        print("\nReturning to main menu...")  # Return to the main menu

# Function to connect to a peer for direct communication
def connect_to_peer(peer_id, peer_ip, peer_port, chat_active):
    """Connects to a peer and starts a chat session."""
    try:
        peer_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        peer_socket.connect((peer_ip, int(peer_port)))  # Connect to the peer by IP and port
        print(f"Connected to {peer_id}")
        chat_active[0] = True  # Indicate the chat is active

        # Start a new thread to listen for incoming messages from the peer
        threading.Thread(target=receive_messages, args=(peer_socket, chat_active)).start()

        while chat_active[0]:  # While the chat is still active
            message = input("[Send]: ")  # Get the message to send
            peer_socket.send(message.encode())  # Send the message to the peer
            print(f"[Send]: {message}")  # Print the message being sent

            if message == "EOM":  # If the user types "EOM", end the chat
                chat_active[0] = False
                break

    except Exception as e:
        print(f"Connection error: {e}")  # Print any connection errors
    finally:
        peer_socket.close()  # Close the peer connection
        print("\nReturning to main menu...")  # Return to the main menu

# Function to receive and display messages from the peer
def receive_messages(peer_socket, chat_active):
    """Listens for messages from the peer and prints them."""
    while chat_active[0]:  # While the chat is active
        try:
            data = peer_socket.recv(1024).decode()  # Receive a message from the peer
            if not data:  # If there's no data, the connection is closed
                break
            if data == "EOM":  # If the message is "EOM", the peer ended the chat
                print("\n[Notification] Peer ended the chat")
                chat_active[0] = False
                break
            print(f"\n[Received]: {data}")  # Print the received message
        except:
            break  # Handle any errors by breaking the loop

# Main function to control the client-side behavior
def main():
    server_host = '172.21.132.194'  # Server host (localhost for local communication)
    server_port = 10001  # Port for server communication
    user_id = input("Enter your user ID: ")  # Get the user ID from the user
    p2p_port = get_free_port()  # Get a free port for P2P communication

    # Connect to the server
    server_socket = connect_to_server(server_host, server_port, user_id, p2p_port)

    # Flags to control the running state and chat status
    running = [True]
    chat_active = [False]

    # Start the P2P listener to accept incoming connections
    threading.Thread(target=start_p2p_listener, args=(p2p_port, running, chat_active)).start()

    # Main command loop
    while running[0]:
        command = input("\nEnter command (LIST/CONNECT): ").upper()  # Prompt for a command

        if command == "LIST":
            # Request and display the list of users from the server
            users = get_user_list(server_socket)
            print("Connected users:")
            for user in users:
                print(user)
        elif command == "CONNECT":
            # Ask for the peer ID to connect to
            peer_id = input("Enter peer ID to connect: ")
            users = get_user_list(server_socket)  # Get the list of connected users
            peer_info = next((u for u in users if u.startswith(peer_id)), None)  # Find the peer by ID

            if peer_info:
                # Extract peer IP and port from the user list
                parts = peer_info.split(':')
                peer_ip, peer_port = parts[1], parts[2]
                connect_to_peer(peer_id, peer_ip, peer_port, chat_active)  # Connect to the peer
            else:
                print("Peer not found")  # If the peer ID isn't found, print an error
        else:
            print("Invalid command. Please enter LIST or CONNECT.")  # Handle invalid commands

if __name__ == "__main__":
    main()  # Run the main function
