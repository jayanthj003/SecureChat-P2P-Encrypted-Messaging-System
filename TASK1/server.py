import socket

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server_socket.bind(('127.0.0.1', 10001))

server_socket.listen(2)

while(True):
    client_socket, client_addr = server_socket.accept()

    while(True):
        message = client_socket.recv(1024)
        data = message.decode()

        if(data == "END"):
            break

        try:
            answer = eval(data)
            answer = str(answer)
            client_socket.sendall(answer.encode())
        except:
            response = "Wrong expression"
            client_socket.sendall(response.encode())
            
    client_socket.close()