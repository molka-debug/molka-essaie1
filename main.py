from tkinter import *
import tkinter.messagebox as msg
from db import get_connection

def login():
    user = entry_user.get()
    pwd = entry_pass.get()

    if user == "" or pwd == "":
        msg.showerror("Erreur", "Champs vides")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM Users WHERE username=%s AND password=%s",
        (user, pwd)
    )

    if cursor.fetchone():
        msg.showinfo("Succès", "Connexion OK")
    else:
        msg.showerror("Erreur", "Incorrect")

    cursor.close()
    conn.close()

# Fenêtre principale
root = Tk()
root.title("Login")
root.geometry("300x200")  # taille fenêtre

# Frame pour centrer les éléments
frame = Frame(root)
frame.pack(pady=20)

# Label + champ username
Label(frame, text="Nom d'utilisateur").grid(row=0, column=0, pady=5)
entry_user = Entry(frame)
entry_user.grid(row=0, column=1, pady=5)

# Label + champ password
Label(frame, text="Mot de passe").grid(row=1, column=0, pady=5)
entry_pass = Entry(frame, show="*")
entry_pass.grid(row=1, column=1, pady=5)

# Bouton login
Button(frame, text="Se connecter", command=login).grid(row=2, columnspan=2, pady=10)

root.mainloop()
