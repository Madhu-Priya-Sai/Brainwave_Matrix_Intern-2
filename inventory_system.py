import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3


# ---------------- Database Setup ----------------
conn = sqlite3.connect("inventory.db")
cursor = conn.cursor()

# Users Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# Inventory Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    quantity INTEGER,
    price REAL
)
""")

conn.commit()


# ---------------- User Authentication ----------------
def register_user(username, password):
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def login_user(username, password):
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return cursor.fetchone() is not None


# ---------------- Inventory Functions ----------------
def add_product(name, quantity, price):
    cursor.execute("INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)", (name, quantity, price))
    conn.commit()


def update_product(product_id, name, quantity, price):
    cursor.execute("UPDATE products SET name=?, quantity=?, price=? WHERE id=?", (name, quantity, price, product_id))
    conn.commit()


def delete_product(product_id):
    cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()


def fetch_products():
    cursor.execute("SELECT * FROM products")
    return cursor.fetchall()


def low_stock_products(threshold=5):
    cursor.execute("SELECT * FROM products WHERE quantity <= ?", (threshold,))
    return cursor.fetchall()


def sales_summary():
    cursor.execute("SELECT SUM(quantity), SUM(quantity*price) FROM products")
    return cursor.fetchone()


# ---------------- GUI ----------------
class InventoryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Inventory Management System")
        self.root.geometry("800x500")

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        self.build_login_screen()

    # -------- Login/Register Screen --------
    def build_login_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.root, padx=20, pady=20)
        frame.pack(expand=True)

        tk.Label(frame, text="Login", font=("Arial", 18)).grid(row=0, column=0, columnspan=2)

        tk.Label(frame, text="Username").grid(row=1, column=0, pady=5)
        tk.Entry(frame, textvariable=self.username_var).grid(row=1, column=1, pady=5)

        tk.Label(frame, text="Password").grid(row=2, column=0, pady=5)
        tk.Entry(frame, textvariable=self.password_var, show="*").grid(row=2, column=1, pady=5)

        tk.Button(frame, text="Login", command=self.login).grid(row=3, column=0, pady=10)
        tk.Button(frame, text="Register", command=self.register).grid(row=3, column=1, pady=10)

    def login(self):
        if login_user(self.username_var.get(), self.password_var.get()):
            self.build_dashboard()
        else:
            messagebox.showerror("Error", "Invalid credentials!")

    def register(self):
        if register_user(self.username_var.get(), self.password_var.get()):
            messagebox.showinfo("Success", "User registered successfully!")
        else:
            messagebox.showerror("Error", "Username already exists!")

    # -------- Dashboard --------
    def build_dashboard(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Inventory Dashboard", font=("Arial", 18)).pack(pady=10)

        self.tree = ttk.Treeview(self.root, columns=("ID", "Name", "Quantity", "Price"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Price", text="Price")
        self.tree.pack(fill="both", expand=True)

        self.refresh_products()

        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Add Product", command=self.add_product_popup).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Edit Product", command=self.edit_product_popup).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="Delete Product", command=self.delete_product).grid(row=0, column=2, padx=10)
        tk.Button(btn_frame, text="Low Stock Alert", command=self.show_low_stock).grid(row=0, column=3, padx=10)
        tk.Button(btn_frame, text="Sales Summary", command=self.show_sales_summary).grid(row=0, column=4, padx=10)

    def refresh_products(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for product in fetch_products():
            self.tree.insert("", "end", values=product)

    def add_product_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title("Add Product")

        name_var = tk.StringVar()
        qty_var = tk.IntVar()
        price_var = tk.DoubleVar()

        tk.Label(popup, text="Name").grid(row=0, column=0)
        tk.Entry(popup, textvariable=name_var).grid(row=0, column=1)

        tk.Label(popup, text="Quantity").grid(row=1, column=0)
        tk.Entry(popup, textvariable=qty_var).grid(row=1, column=1)

        tk.Label(popup, text="Price").grid(row=2, column=0)
        tk.Entry(popup, textvariable=price_var).grid(row=2, column=1)

        def save():
            add_product(name_var.get(), qty_var.get(), price_var.get())
            self.refresh_products()
            popup.destroy()

        tk.Button(popup, text="Save", command=save).grid(row=3, column=0, columnspan=2)

    def edit_product_popup(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "No product selected")
            return
        values = self.tree.item(selected, "values")

        popup = tk.Toplevel(self.root)
        popup.title("Edit Product")

        name_var = tk.StringVar(value=values[1])
        qty_var = tk.IntVar(value=values[2])
        price_var = tk.DoubleVar(value=values[3])

        tk.Label(popup, text="Name").grid(row=0, column=0)
        tk.Entry(popup, textvariable=name_var).grid(row=0, column=1)

        tk.Label(popup, text="Quantity").grid(row=1, column=0)
        tk.Entry(popup, textvariable=qty_var).grid(row=1, column=1)

        tk.Label(popup, text="Price").grid(row=2, column=0)
        tk.Entry(popup, textvariable=price_var).grid(row=2, column=1)

        def save():
            update_product(values[0], name_var.get(), qty_var.get(), price_var.get())
            self.refresh_products()
            popup.destroy()

        tk.Button(popup, text="Save", command=save).grid(row=3, column=0, columnspan=2)

    def delete_product(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "No product selected")
            return
        values = self.tree.item(selected, "values")
        delete_product(values[0])
        self.refresh_products()

    def show_low_stock(self):
        products = low_stock_products()
        if products:
            msg = "\n".join([f"{p[1]} (Qty: {p[2]})" for p in products])
            messagebox.showwarning("Low Stock Alert", msg)
        else:
            messagebox.showinfo("Low Stock Alert", "No products are low in stock.")

    def show_sales_summary(self):
        total_qty, total_value = sales_summary()
        messagebox.showinfo("Sales Summary", f"Total Items: {total_qty}\nTotal Value: ₹{total_value:.2f}")


# ---------------- Run App ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryApp(root)
    root.mainloop()