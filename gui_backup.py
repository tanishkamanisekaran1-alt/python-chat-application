import tkinter as tk
from tkinter import simpledialog, messagebox
import socket
import threading


# ==========================================
# Create Main Window
# ==========================================

window = tk.Tk()
window.withdraw()


# ==========================================
# Ask for Username
# ==========================================

username = simpledialog.askstring(
    "Username",
    "Enter your username:",
    parent=window
)

# If user cancels username
if not username:
    window.destroy()
    exit()


# ==========================================
# Connect to Server
# ==========================================

client = socket.socket()

try:
    client.connect(("localhost", 12345))
    client.send(username.encode())

except Exception as e:
    messagebox.showerror(
        "Connection Error",
        "Could not connect to the server.\n"
        "Make sure server.py is running."
    )
    window.destroy()
    exit()


# Show main window
window.deiconify()


# ==========================================
# Window Settings
# ==========================================

window.title(f"Python Chat - {username}")
window.geometry("650x550")


# ==========================================
# Chat Area
# ==========================================

chat_frame = tk.Frame(window)
chat_frame.pack(pady=10)


scrollbar = tk.Scrollbar(chat_frame)

chat_area = tk.Text(
    chat_frame,
    height=25,
    width=70,
    state=tk.DISABLED,
    yscrollcommand=scrollbar.set
)

scrollbar.config(command=chat_area.yview)

chat_area.pack(side=tk.LEFT)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


# ==========================================
# Message Entry
# ==========================================

input_frame = tk.Frame(window)
input_frame.pack(fill=tk.X, padx=10, pady=10)


message_entry = tk.Entry(input_frame, width=55)
message_entry.pack(side=tk.LEFT, padx=5)


# ==========================================
# Function to Display Messages
# ==========================================

def display_message(message):

    chat_area.config(state=tk.NORMAL)

    chat_area.insert(tk.END, message + "\n")

    chat_area.config(state=tk.DISABLED)

    chat_area.see(tk.END)


# ==========================================
# Send Message
# ==========================================

def send_message():

    message = message_entry.get().strip()

    if not message:
        return


    # --------------------------
    # Clear chat
    # --------------------------

    if message == "/clear":

        chat_area.config(state=tk.NORMAL)

        chat_area.delete("1.0", tk.END)

        chat_area.config(state=tk.DISABLED)

        message_entry.delete(0, tk.END)

        return


    # --------------------------
    # Exit application
    # --------------------------

    if message == "/exit":

        try:
            client.close()
        except:
            pass

        window.destroy()

        return


    # --------------------------
    # Send message to server
    # --------------------------

    try:

        client.send(message.encode())

        message_entry.delete(0, tk.END)

    except:

        display_message("Connection to server lost.")


# ==========================================
# Send Button
# ==========================================

send_button = tk.Button(
    input_frame,
    text="Send",
    command=send_message,
    width=8
)

send_button.pack(side=tk.LEFT)


# ==========================================
# Press Enter to Send
# ==========================================

message_entry.bind(
    "<Return>",
    lambda event: send_message()
)


# ==========================================
# Receive Messages
# ==========================================

def receive_messages():

    while True:

        try:

            message = client.recv(1024).decode()

            if not message:
                break

            # Update GUI safely using after()
            window.after(
                0,
                display_message,
                message
            )

        except:

            break


# ==========================================
# Start Receive Thread
# ==========================================

receive_thread = threading.Thread(
    target=receive_messages,
    daemon=True
)

receive_thread.start()


# ==========================================
# Close Window
# ==========================================

def close_window():

    try:
        client.close()
    except:
        pass

    window.destroy()


window.protocol(
    "WM_DELETE_WINDOW",
    close_window
)


# Put cursor in message box
message_entry.focus()


# ==========================================
# Start GUI
# ==========================================

window.mainloop()