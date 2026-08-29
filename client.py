import socket
import threading
def receive_messages():
    while True:
        reply = client.recv(1024)

        message = reply.decode()

        print("Server:", message)
print("Client started")

client = socket.socket()

print("Trying to connect...")

client.connect(("localhost", 12345))

print("Connected to the server!")
receive_thread = threading.Thread(target=receive_messages)
receive_thread.start()
while True:
    message = input("Enter a message: ")

    if message == "exit":
        break

    client.send(message.encode())
    print("Message sent!")

client.close()
print("Disconnected from the server.")