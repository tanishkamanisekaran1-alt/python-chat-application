import socket
import threading

# ==========================================
# Create Server
# ==========================================

server = socket.socket()
server.bind(("localhost", 12345))
server.listen()

print("Server is waiting for clients...")


# ==========================================
# Store Clients and Usernames
# ==========================================

clients = []
usernames = {}


# ==========================================
# Broadcast Message
# ==========================================

def broadcast(message):
    for client in clients:
        try:
            client.send(message)
        except:
            pass


# ==========================================
# Handle Client
# ==========================================

def handle_client(client):

    while True:

        try:
            data = client.recv(1024)

            if not data:
                break

            message = data.decode().strip()


            # --------------------------
            # /users command
            # --------------------------

            if message == "/users":

                user_list = "Online Users:\n"

                for name in usernames.values():
                    user_list += f"- {name}\n"

                client.send(user_list.encode())

                continue


            # --------------------------
            # /help command
            # --------------------------

            if message == "/help":

                help_text = (
                    "Available Commands:\n"
                    "/help - Show all commands\n"
                    "/users - Show online users\n"
                    "/clear - Clear your chat window\n"
                    "/exit - Exit the application"
                )

                client.send(help_text.encode())

                continue


            # --------------------------
            # Normal Message
            # --------------------------

            username = usernames.get(client, "Unknown User")

            full_message = f"{username}: {message}"

            print(full_message)


            # Save message to chat log

            with open("chat_log.txt", "a") as file:
                file.write(full_message + "\n")


            # Send message to everyone

            broadcast(full_message.encode())


        except Exception as e:

            print("Error:", e)

            break


    # ==========================================
    # Client Disconnected
    # ==========================================

    username = usernames.get(client, "Unknown User")

    leave_message = f"{username} left the chat."

    print(leave_message)


    # Save leave message

    with open("chat_log.txt", "a") as file:
        file.write(leave_message + "\n")


    # Notify other clients

    broadcast(leave_message.encode())


    # Remove client

    if client in clients:
        clients.remove(client)

    if client in usernames:
        del usernames[client]

    client.close()


# ==========================================
# Accept Clients
# ==========================================

while True:

    client, address = server.accept()

    print("Client connected!")
    print("Address:", address)


    # Receive username

    username = client.recv(1024).decode().strip()


    # Store client

    clients.append(client)
    usernames[client] = username


    print(username, "joined the chat.")
    print("Total clients:", len(clients))


    # Join notification

    join_message = f"{username} joined the chat."

    with open("chat_log.txt", "a") as file:
        file.write(join_message + "\n")


    broadcast(join_message.encode())


    # Start client thread

    client_thread = threading.Thread(
        target=handle_client,
        args=(client,),
        daemon=True
    )

    client_thread.start()