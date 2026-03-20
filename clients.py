# ================= IMPORTS =================
from tkinter import *
from tkinter import ttk
import tkinter.messagebox as msg  # Pour les messages d'erreur ou confirmation
from db import get_connection  # Fonction personnalisée pour se connecter à MySQL
import csv  # Pour exporter les données en CSV
import re  # Pour validation email

# ================= FENETRE PRINCIPALE =================
root = Tk()
root.title("Gestion Clients")
root.geometry("1000x600")

# ================= FRAME TREEVIEW =================
tree_frame = Frame(root)
tree_frame.pack(pady=10, fill=BOTH, expand=True)

# Scrollbars verticales et horizontales
scroll_y = Scrollbar(tree_frame, orient=VERTICAL)
scroll_y.pack(side=RIGHT, fill=Y)
scroll_x = Scrollbar(tree_frame, orient=HORIZONTAL)
scroll_x.pack(side=BOTTOM, fill=X)

# ================= TREEVIEW =================
tree = ttk.Treeview(
    tree_frame,
    columns=("id", "nom", "prenom", "email"),
    show="headings",
    yscrollcommand=scroll_y.set,
    xscrollcommand=scroll_x.set,
    height=15
)
scroll_y.config(command=tree.yview)
scroll_x.config(command=tree.xview)

# Colonnes
tree.heading("id", text="ID")
tree.heading("nom", text="Nom")
tree.heading("prenom", text="Prénom")
tree.heading("email", text="Email")

tree.column("id", width=50, anchor=CENTER)
tree.column("nom", width=200, anchor=W)
tree.column("prenom", width=200, anchor=W)
tree.column("email", width=250, anchor=W)

tree.pack(fill=BOTH)

# ================= FORMULAIRE =================
form_frame = Frame(root)
form_frame.pack(pady=10)

Label(form_frame, text="Nom").grid(row=0, column=0, padx=5, pady=5)
entry_nom = Entry(form_frame)
entry_nom.grid(row=0, column=1, padx=5, pady=5)

Label(form_frame, text="Prénom").grid(row=1, column=0, padx=5, pady=5)
entry_prenom = Entry(form_frame)
entry_prenom.grid(row=1, column=1, padx=5, pady=5)

Label(form_frame, text="Email").grid(row=2, column=0, padx=5, pady=5)
entry_email = Entry(form_frame)
entry_email.grid(row=2, column=1, padx=5, pady=5)

# ================= VALIDATION EMAIL =================
def is_valid_email(email):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email)

# ================= FONCTION DE CHARGEMENT =================
def load_clients():
    """Charge les clients depuis la base MySQL dans le Treeview"""
    tree.delete(*tree.get_children())
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nom, prenom, email FROM Clients")
        for row in cursor.fetchall():
            tree.insert("", END, values=row)
    except Exception as e:
        msg.showerror("Erreur", str(e))
    finally:
        cursor.close()
        conn.close()

# ================= FONCTION AJOUTER =================
# ================= FONCTION CLEAR =================
def clear_fields():
    """Désélectionne + vide tous les champs (corrigé)"""

    # 🔴 1. Supprimer complètement la sélection
    tree.selection_remove(tree.selection())

    # 🔴 2. Supprimer le focus (TRÈS IMPORTANT)
    tree.focus("")

    # 🔴 3. Vider les champs
    entry_nom.delete(0, END)
    entry_prenom.delete(0, END)
    entry_email.delete(0, END)

# ================= FONCTION AJOUTER =================
def add_client():
    """Ajoute un client dans la base"""

    nom = entry_nom.get().strip()
    prenom = entry_prenom.get().strip()
    email = entry_email.get().strip()

    # Validation
    if not nom or not prenom or not email:
        msg.showerror("Erreur", "Veuillez remplir tous les champs")
        return

    if "@" not in email or "." not in email:
        msg.showerror("Erreur", "Email incorrect")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Vérifier doublon email
        cursor.execute("SELECT * FROM Clients WHERE email=%s", (email,))
        if cursor.fetchone():
            msg.showerror("Erreur", "Email déjà existant")
            return

        # INSERT
        cursor.execute(
            "INSERT INTO Clients (nom, prenom, email) VALUES (%s, %s, %s)",
            (nom, prenom, email)
        )

        conn.commit()

        load_clients()
        clear_fields()

        

    except Exception as e:
        msg.showerror("Erreur", str(e))
    finally:
        cursor.close()
        conn.close()

# ================= FONCTION MODIFIER =================
def fill_form(event=None):
    """Remplit le formulaire avec les valeurs du client sélectionné"""
    selected = tree.focus()
    if selected:
        values = tree.item(selected)['values']
        entry_nom.delete(0, END)
        entry_prenom.delete(0, END)
        entry_email.delete(0, END)
        entry_nom.insert(0, values[1])
        entry_prenom.insert(0, values[2])
        entry_email.insert(0, values[3])

# Lier le clic sur Treeview à cette fonction
tree.bind("<<TreeviewSelect>>", fill_form)
def edit_client():
    selected = tree.focus()
    if not selected:
        msg.showerror("Erreur", "Sélectionnez un client à modifier")
        return

    values = tree.item(selected)['values']
    client_id = values[0]

    # Récupération des valeurs (garde l'ancienne si le champ est vide)
    nom = entry_nom.get().strip() or values[1]
    prenom = entry_prenom.get().strip() or values[2]
    email = entry_email.get().strip() or values[3]

    # Validation email seulement si modifié
    if email != values[3] and not is_valid_email(email):
        msg.showerror("Erreur", "Email invalide")
        return

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Vérification doublon email si modifié
        if email != values[3]:
            cursor.execute("SELECT id FROM Clients WHERE email=%s AND id!=%s", (email, client_id))
            if cursor.fetchone():
                msg.showerror("Erreur", "Email déjà utilisé par un autre client")
                return

        # Mise à jour
        cursor.execute(
            "UPDATE Clients SET nom=%s, prenom=%s, email=%s WHERE id=%s",
            (nom, prenom, email, client_id)
        )
        conn.commit()
        
        # Rafraîchir l'affichage et vider les champs
        load_clients()
        entry_nom.delete(0, END)
        entry_prenom.delete(0, END)
        entry_email.delete(0, END)
        msg.showinfo("Succès", "Client mis à jour avec succès")

    except Exception as e:
        msg.showerror("Erreur", f"Erreur lors de la modification : {e}")
    finally:
        if conn:
            cursor.close()
            conn.close()

# ================= FONCTION SUPPRIMER =================
def delete_client():
    selected = tree.focus()
    if not selected:
        msg.showerror("Erreur", "Sélectionnez un client à supprimer")
        return

    if not msg.askyesno("Confirmation", "Voulez-vous vraiment supprimer ce client ?"):
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()
        client_id = tree.item(selected)['values'][0]
        cursor.execute("DELETE FROM Clients WHERE id=%s", (client_id,))
        conn.commit()
        load_clients()
    except Exception as e:
        msg.showerror("Erreur", str(e))
    finally:
        cursor.close()
        conn.close()

# ================= BARRE DE RECHERCHE =================
def search_clients(event=None):
    """Recherche dynamique par nom ou prénom"""
    keyword = entry_search.get().strip()
    tree.delete(*tree.get_children())
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT id, nom, prenom, email 
               FROM Clients 
               WHERE nom LIKE %s 
               OR prenom LIKE %s 
               OR email LIKE %s""",
            (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")
        )
        for row in cursor.fetchall():
            tree.insert("", END, values=row)
    except Exception as e:
        msg.showerror("Erreur", str(e))
    finally:
        cursor.close()
        conn.close()



search_frame = Frame(root)
search_frame.pack(pady=5)
Label(search_frame, text="Recherche").pack(side=LEFT)
entry_search = Entry(search_frame)
entry_search.pack(side=LEFT, padx=5)
Button(search_frame, text="Rechercher", command=search_clients).pack(side=LEFT)

# ================= EXPORT CSV =================
def export_csv():
    with open("clients_export.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Nom", "Prénom", "Email"])
        for row_id in tree.get_children():
            writer.writerow(tree.item(row_id)['values'])
    msg.showinfo("Export", "Export CSV effectué avec succès !")

Button(root, text="Exporter CSV", command=export_csv).pack(pady=5)

# ================= BOUTONS AJOUT / MODIF / SUPPR =================
button_frame = Frame(root)
button_frame.pack(pady=5)

Button(button_frame, text="Nouveau", command=clear_fields, width=15).grid(row=0, column=0, padx=5)
Button(button_frame, text="Ajouter", command=add_client, width=15).grid(row=0, column=1, padx=5)
Button(button_frame, text="Modifier", command=edit_client, width=15).grid(row=0, column=2, padx=5)
Button(button_frame, text="Supprimer", command=delete_client, width=15).grid(row=0, column=3, padx=5)

# ================= INITIALISATION =================
load_clients()
root.mainloop()