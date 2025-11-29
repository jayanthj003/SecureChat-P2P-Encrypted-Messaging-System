# TASK 1 - Socket-Based Calculator: Server and Client

## Overview

This project is a simple demonstration of how a server and client can communicate using Python’s `socket` library. The server listens for incoming connections, processes basic arithmetic calculations, and sends back the result to the client. If the client sends an invalid expression, the server will respond with an error message. This is a great example of how to use sockets for communication between a server and client in Python.

### How It Works

#### Server
- The server listens on `127.0.0.1` (localhost) and port `10001`.
- It accepts connections from clients and processes arithmetic expressions that the client sends.
- Using Python’s `eval()` function, the server evaluates the expression.
- If the expression is valid, the server sends the result back to the client. Otherwise, it sends an error message saying "Wrong expression".
- The server will continue to process requests until the client sends the message `"END"`, which tells the server to close the connection.

#### Client
- The client connects to the server on `127.0.0.1` at port `10001`.
- It sends arithmetic expressions to the server and waits for the result.
- If the server returns a valid result, it’s displayed on the client’s screen. If the server returns an error, the client will display the error message.
- The client can continue to send expressions until it types `"END"`, which stops the connection.

## How to Use

### Prerequisites

- Python 3.x or later should be installed on your machine.

### Running the Server

1. Save the server code into a file named `server.py`.
2. Open a terminal or command prompt window.
3. Navigate to the folder where `server.py` is saved.
4. Run the server by entering the following command:
	```bash
	python server.py
	```
5. Once the server starts, it will be waiting for client connections on `127.0.0.1` (localhost) at port `10001`.






# TASK 2-  Peer-to-Peer Chat Application

## Overview

This project implements a simple **Peer-to-Peer (P2P) chat application**. The setup consists of two main parts: a **Server** and a **Client**. Here's a quick summary of what each part does:

### Server

- The **Server** manages user connections. It keeps track of all clients that are connected and their P2P ports.
- Each client connects to the server with a **unique user ID** and a **P2P port**.
- The server allows clients to request a list of all currently connected users.
- It handles multiple clients simultaneously using **threads**.

### Client

- The **Client** connects to the server by providing a **user ID** and a **P2P port**.
- Once connected to the server, the client can:
  - **LIST**: View a list of all users connected to the server.
  - **CONNECT**: Choose a peer from the list and start a P2P chat with them.
  - **EOM (End of Message)**: End the conversation and return to the main menu.
- Communication between clients is handled through a **direct P2P connection**.

---

## Features

- **Real-Time Messaging**: Once a client connects to another peer, messages can be sent and received in real-time.
- **Peer-to-Peer Communication**: Messages are sent directly between peers, without involving the server once the connection is established.
- **Multithreading**: Both the server and client use threads to handle multiple tasks, such as sending and receiving messages simultaneously.
- **Dynamic Port Management**: Clients automatically pick an available port for their P2P communication.

---

## How to Run the Application

### Step 1: Run the Server

1. Open a terminal and navigate to the folder containing the server script (`server.py`).
2. Start the server by running the following command:
   ```bash
   python server.py

### Step 2: Run the Client

1. Open a terminal and navigate to the folder containing the server script (`client.py`).
2. Start the server by running the following command:
   ```bash
   python client.py
3. Connect both the clients to each other, by going into COMMAND option, and writing, each other's id.







# TASK 3- Peer-to-Peer Encrypted Chat Application

## Overview

This application implements a secure **Peer-to-Peer (P2P)** encrypted chat system, using **Diffie-Hellman key exchange** for generating a shared secret and **AES encryption** to ensure the confidentiality of messages. The application consists of two parts:

1. **Server**: Manages client registrations, handles connections, and facilitates the initial exchange of information between peers.
2. **Client**: Connects to the server, establishes a secure communication channel with a peer using Diffie-Hellman, and sends/receives encrypted messages using AES encryption.

## Key Features:

### 1. Server Implementation:
   - The server listens on port `10005` for incoming client connections.
   - Clients register by providing a **user ID** and a **P2P port**.
   - The server maintains a list of all connected clients and provides a way to retrieve a list of currently connected users.
   - It also helps clients to initiate peer-to-peer communication by passing the necessary details, but the direct message exchange happens between clients, not the server.

### 2. Client Implementation:
   - Each client connects to the server with a unique **user ID** and a **P2P port**.
   - After the initial connection, clients use **Diffie-Hellman key exchange** to securely generate a shared secret with a peer.
   - This shared secret is then used to derive an AES encryption key, which is used to encrypt and decrypt messages.
   - Clients can send encrypted messages to peers, and they can also list available peers or connect to them for secure chat.

### 3. Diffie-Hellman Key Exchange:
   - The **Diffie-Hellman algorithm** is used to securely exchange keys between clients.
   - Clients exchange their public keys and calculate a shared secret, which is then used to derive the AES encryption key.
   - This ensures that only the two communicating peers know the encryption key, without needing to share it directly.

### 4. AES Encryption:
   - **AES (Advanced Encryption Standard)** is used to encrypt and decrypt messages between peers.
   - Once the Diffie-Hellman exchange is complete and the shared secret is established, a 16-byte AES key is derived.
   - All messages are encrypted using this AES key, ensuring that communication between peers is private and secure.
   - The server is not involved in the direct exchange of messages, maintaining privacy.

---

## Instructions for Running the Application:

### 1. Install Dependencies:
   - To run the application, you’ll need Python 3.x installed on your system.
   - Install the necessary Python library for AES encryption:
 	```bash
 	pip install pycryptodome
 	```

### 2. Start the Server:
   - Open a terminal and navigate to the folder containing the server script (`server.py`).
   - Start the server by running:
 	```bash
 	python server.py
 	```
   - The server will listen on port `10005` for incoming client connections and handle client registrations.

### 3. Start the Client:
   - Open another terminal and navigate to the directory containing the client script (`client.py`).
   - Run the client by executing:
 	```bash
 	python client.py
 	```
   - When prompted, enter a **user ID** (e.g., `Alice`) and a **P2P port** (e.g., `50000`).
   - The client will connect to the server, register itself, and then allow you to send and receive encrypted messages.

### 4. Client-to-Client Communication:
   - Once connected, the client will show a menu with the following options:
 	- **LIST**: Retrieve a list of currently connected users on the server.
 	- **CONNECT**: Choose a peer from the list and establish a secure connection.
   - When connecting to a peer, the **Diffie-Hellman key exchange** will take place, which will generate a shared AES key for encrypted communication.
   - After the connection is established, you can send encrypted messages. To end the chat, type `EOM` (End Of Message).

### 5. Ending the Session:
   - To terminate the conversation, type `EOM` in the message prompt.
   - This will notify the peer that the chat session has ended, and the connection will be closed.

---

## Important Notes:
- **Diffie-Hellman Key Exchange**: This ensures that each pair of communicating clients can independently generate the same shared secret for encryption without actually transmitting the secret.
- **AES Encryption**: Messages exchanged between peers are encrypted using AES to ensure confidentiality.
- **Server Role**: The server only facilitates the initial registration and connection between peers. Once connected, communication occurs directly between peers, with no involvement from the server.
- **Multithreading**: The application uses multithreading to allow for simultaneous sending and receiving of messages during the chat.

---

## Conclusion

By following the steps above, you will have set up a secure, encrypted peer-to-peer messaging system using Diffie-Hellman for key exchange and AES for encryption. This ensures that all communications between peers are kept private, and no sensitive data is exposed during the exchange.




#   TASK-4 Peer-to-Peer Encrypted Chat Application

## Overview

Welcome to the Peer-to-Peer Encrypted Chat Application! This app allows users to communicate securely, sending encrypted messages using **AES** (Advanced Encryption Standard). The heart of the system relies on **Diffie-Hellman key exchange** to establish a shared secret between peers. This shared secret is then used to create an AES encryption key that keeps the conversation safe and private.

## How It Works

### 1. **Server Side**
   - The **server** is responsible for handling user registrations and helping clients find other users to chat with.
   - It listens on port `10007` and allows clients to connect by providing a user ID and a P2P port for direct communication.
   - While the server helps with the initial connection setup, it doesn't get involved in the actual messaging between peers — that happens directly between clients.

### 2. **Client Side**
   - Each **client** connects to the server using a unique user ID and a P2P port.
   - After connecting, clients perform a **Diffie-Hellman key exchange** to generate a shared secret. This secret is used to derive an **AES key**, which is then used to encrypt and decrypt messages.
   - Once connected, clients can send and receive encrypted messages, list available peers, and even connect with a specific peer to chat directly.

### 3. **Diffie-Hellman Key Exchange**
   - The **Diffie-Hellman** protocol ensures that both peers can create the same shared secret without ever actually sending the secret over the network.
   - After the exchange of public keys, each peer calculates the shared secret independently, which is then used to derive the AES encryption key.
   - This method ensures that even if someone is eavesdropping on the connection, they won't be able to decrypt the messages.

### 4. **AES Encryption**
   - **AES encryption** ensures that the messages exchanged between peers are kept private and secure.
   - Once the Diffie-Hellman exchange is complete, both peers generate the same AES key. This key is then used to encrypt the messages before sending and decrypt them upon receiving.

---

## Getting Started

### 1. **Install Dependencies**
Before running the application, make sure you have **Python 3.x** installed. You'll also need to install a couple of Python libraries to handle encryption. Run the following command to install the dependencies:

```bash
pip install pycryptodome

## Instruction for running, same as TASK 3



CONTRIBUTIONS

DIVYANSHU

Implemented P2P chat Application, and task 1

JAYANTH Added AES features, and encryption




ANTI-PLAGIARISM STATEMENT <Include it in your report>
We certify that this assignment/report is our own work, based on our personal study and/or research
and that we have acknowledged all material and sources used in its preparation, whether books, articles,
packages, datasets, reports, lecture notes, or any other document, electronic or personal communication.
We also certify that this assignment/report has not previously been submitted for assessment/project in any
other course lab, except where specific permission has been granted from all course instructors involved, or
at any other time in this course, and that we have not copied in part or whole or otherwise plagiarized the
work of other students and/or persons. We pledge to uphold the principles of honesty and responsibility at
CSE@IITH. In addition, We understand my responsibility to report honor violations by other students if
we become aware of it.
Names: Divyanshu, Jayanth
Date: 4/02/2025
Signature: Divyanshu, Jayanth