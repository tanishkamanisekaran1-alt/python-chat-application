import tkinter as tk
from tkinter import simpledialog, messagebox
import socket
import threading

# ------------------ Username ------------------
window = tk.Tk()
window.withdraw()

username = simpledialog.askstring("Username", "Enter your username:")

if not username:
    window.destroy()
    exit()

# ------------------ Connect Server ------------------
client = socket.socket()

try:
    client.connect(("localhost", 12345))
    client.send(username.encode())
except:
    messagebox.showerror("Error", "Server is not running!")
    window.destroy()
    exit()

window.deiconify()

# ------------------ Window ------------------
window.title(f"Python Chat - {username}")
window.geometry("700x600")
window.configure(bg="#F3F4F6")

# ------------------ Header ------------------
header = tk.Frame(window, bg="#1E88E5", height=60)
header.pack(fill="x")

title = tk.Label(
    header,
    text="💬 Python Chat Application",
    bg="#1E88E5",
    fg="white",
    font=("Arial", 16, "bold")
)
title.pack(pady=(8, 0))

user_label = tk.Label(
    header,
    text=f"Logged in as: {username}",
    bg="#1E88E5",
    fg="white",
    font=("Arial", 11)
)
user_label.pack()

# ------------------ Chat Area ------------------
chat_frame = tk.Frame(window, bg="#F3F4F6")
chat_frame.pack(padx=10, pady=10, fill="both", expand=True)

scrollbar = tk.Scrollbar(chat_frame)

chat_area = tk.Text(
    chat_frame,
    wrap="word",
    state=tk.DISABLED,
    font=("Arial", 11),
    yscrollcommand=scrollbar.set
)

scrollbar.config(command=chat_area.yview)

chat_area.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# ------------------ Input Area ------------------
input_frame = tk.Frame(window, bg="#F3F4F6")
input_frame.pack(fill="x", padx=10, pady=10)

message_entry = tk.Entry(
    input_frame,
    font=("Arial", 12),
    width=45
)
message_entry.pack(side="left", padx=(0, 10), fill="x", expand=True)

# ------------------ Display Message ------------------
def display_message(message):
    chat_area.config(state=tk.NORMAL)
    chat_area.insert(tk.END, message + "\n")
    chat_area.config(state=tk.DISABLED)
    chat_area.see(tk.END)

# ------------------ Send Message ------------------
def send_message():
    message = message_entry.get().strip()

    if not message:
        return

    # Clear chat window
    if message == "/clear":
        chat_area.config(state=tk.NORMAL)
        chat_area.delete("1.0", tk.END)
        chat_area.config(state=tk.DISABLED)
        message_entry.delete(0, tk.END)
        return

    # Exit chat
    if message == "/exit":
        client.close()
        window.destroy()
        return

    try:
        client.send(message.encode())
        message_entry.delete(0, tk.END)
    except:
        display_message("❌ Server disconnected.")

# ------------------ Receive Messages ------------------
def receive_messages():
    while True:
        try:
            message = client.recv(1024).decode()

            if not message:
                break

            window.after(0, display_message, message)

        except:
            break

# ------------------ Buttons ------------------
send_button = tk.Button(
    input_frame,
    text="Send",
    bg="#1E88E5",
    fg="white",
    font=("Arial", 11, "bold"),
    command=send_message,
    width=10
)

send_button.pack(side="right")

# Press Enter to Send
message_entry.bind("<Return>", lambda event: send_message())

# ------------------ Status Bar ------------------
status = tk.Label(
    window,
    text="🟢 Connected",
    bg="#E8F5E9",
    fg="green",
    anchor="w",
    font=("Arial", 10)
)
status.pack(fill="x")

# ------------------ Start Thread ------------------
receive_thread = threading.Thread(target=receive_messages, daemon=True)
receive_thread.start()

# ------------------ Close Window ------------------
def close_window():
    try:
        client.close()
    except:
        pass
    window.destroy()

window.protocol("WM_DELETE_WINDOW", close_window)

message_entry.focus()

window.mainloop()