import socket

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('172.21.132.194', 10001))

while(True):
    message = input("[INPUT] ")

    client_socket.sendall(message.encode())

    if(message == "END"):
        break

    data = client_socket.recv(1024)
    data = int(data)
    
    if(data):
        print(f"[OUTPUT] RESULT: {data}")

    else:
        print("No data")
        break

client_socket.close()