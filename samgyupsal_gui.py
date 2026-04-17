import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import random
from datetime import datetime

# Database setup
def init_db():
    conn = sqlite3.connect('samgyupsal_orders.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY,
                    order_number TEXT,
                    num_customers INTEGER,
                    table_number INTEGER,
                    package TEXT,
                    foods TEXT,
                    total_price REAL,
                    timestamp TEXT
                )''')
    conn.commit()
    conn.close()

def clear_database():
        """Delete all record from the database!!!"""
        try:
            with sqlite3.connect('samgyupsal_orders.db') as conn:
                c = conn.cursor()
                c.execute("DELETE FROM orders")

            return True
        except sqlite3.Error as e:
            print(f"Database error during clearing operation: {e}")
            return False

# Package data
packages = {
    "Basic": {
        "description": "Includes pork belly, rice, and kimchi.",
        "foods": ["Pork Belly (Samgyupsal)", "Steamed Rice", "Kimchi", "Garlic", "Lettuce Wraps"],
        "price": 250.00
    },
    "Premium": {
        "description": "Includes pork belly, beef, rice, kimchi, and sides.",
        "foods": ["Pork Belly (Samgyupsal)", "Beef Brisket", "Steamed Rice", "Kimchi", "Garlic", "Lettuce Wraps", "Soybean Paste Soup", "Pickled Radish"],
        "price": 400.00
    },
    "Deluxe": {
        "description": "Includes pork belly, beef, seafood, rice, kimchi, and premium sides.",
        "foods": ["Pork Belly (Samgyupsal)", "Beef Brisket", "Shrimp", "Steamed Rice", "Kimchi", "Garlic", "Lettuce Wraps", "Soybean Paste Soup", "Pickled Radish", "Eggplant Side", "Mushroom Side"],
        "price": 550.00
    }
}

class SamgyupsalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Samgyupsal Restaurant Ordering System")
        self.root.geometry("600x500")
        
        # Order details
        self.order_details = {
            "num_customers": 0,
            "table_number": 0,
            "chosen_package": "",
            "order_number": "",
            "total_price": 0.0
        }
        
        # Frames for pages
        self.frame1 = tk.Frame(self.root)
        self.frame2 = tk.Frame(self.root)
        self.frame3 = tk.Frame(self.root)
        self.frame4 = tk.Frame(self.root)
        
        self.create_frames()
        self.show_frame(self.frame1)

    def create_frames(self):
        # Page 1: Waiter Paper
        tk.Label(self.frame1, text="Page 1: Waiter Paper", font=("Arial", 16)).pack(pady=10)
        tk.Label(self.frame1, text="Number of Customers:").pack()
        self.num_customers_entry = tk.Entry(self.frame1)
        self.num_customers_entry.pack()
        
        tk.Label(self.frame1, text="Choose Package:").pack(pady=5)
        self.package_var = tk.StringVar()
        self.package_var.set("Basic")
        for pkg in packages:
            tk.Radiobutton(self.frame1, text=f"{pkg}: {packages[pkg]['description']} (Price: Php{packages[pkg]['price']:.2f})", variable=self.package_var, value=pkg).pack(anchor="w")
        
        tk.Button(self.frame1, text="Next", command=self.page1_next).pack(pady=10)
        
        # Page 2: Insert Package and Order Number
        tk.Label(self.frame2, text="Page 2: Insert Chosen Package and Order Number", font=("Arial", 16)).pack(pady=10)
        self.package_label = tk.Label(self.frame2, text="")
        self.package_label.pack()
        self.order_number_label = tk.Label(self.frame2, text="")
        self.order_number_label.pack()
        tk.Button(self.frame2, text="Next", command=lambda: self.show_frame(self.frame3)).pack(pady=10)
        
        # Page 3: Foods in Package
        tk.Label(self.frame3, text="Page 3: Foods Included in the Package", font=("Arial", 16)).pack(pady=10)
        self.foods_listbox = tk.Listbox(self.frame3, height=10, width=50)
        self.foods_listbox.pack()
        self.price_label = tk.Label(self.frame3, text="")
        self.price_label.pack()
        tk.Button(self.frame3, text="Next", command=lambda: self.show_frame(self.frame4)).pack(pady=10)
        
        # Page 4: Receipt
        tk.Label(self.frame4, text="Page 4: Receipt / Overall Serving", font=("Arial", 16)).pack(pady=10)
        self.receipt_text = tk.Text(self.frame4, height=15, width=60)
        self.receipt_text.pack()
        tk.Button(self.frame4, text="Save Order & View All Orders", command=self.save_and_view_orders).pack(pady=5)
        tk.Button(self.frame4, text="New Order", command=self.new_order).pack(pady=5)
    
        #clear database btn
        tk.Button(self.frame4, text="CLEAR ALL ORDERS", command=self.confirm_clear_database, bg='red', fg='white').pack(pady=10)

    def show_frame(self, frame):
        for f in [self.frame1, self.frame2, self.frame3, self.frame4]:
            f.pack_forget()
        frame.pack(fill="both", expand=True)
    
    def page1_next(self):
        try:
            num_customers = int(self.num_customers_entry.get())
            if num_customers <= 0:
                raise ValueError
            self.order_details["num_customers"] = num_customers
            self.order_details["table_number"] = random.randint(1, 20)
            self.order_details["chosen_package"] = self.package_var.get()
            
            # Generate order number
            self.order_details["order_number"] = f"ORD-{random.randint(1000, 9999)}"
            
            # Update Page 2
            self.package_label.config(text=f"Chosen Package: {self.order_details['chosen_package']}")
            self.order_number_label.config(text=f"Order Number: {self.order_details['order_number']}")
            
            # Update Page 3
            foods = packages[self.order_details["chosen_package"]]["foods"]
            self.foods_listbox.delete(0, tk.END)
            for food in foods:
                self.foods_listbox.insert(tk.END, food)
            price = packages[self.order_details["chosen_package"]]["price"]
            self.order_details["total_price"] = price * num_customers
            self.price_label.config(text=f"Total Price: Php{self.order_details['total_price']:.2f}")
            
            self.show_frame(self.frame2)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive number for customers.")
    
    def save_and_view_orders(self):
        # Save to database
        conn = sqlite3.connect('samgyupsal_orders.db')
        c = conn.cursor()
        c.execute('''INSERT INTO orders (order_number, num_customers, table_number, package, foods, total_price, timestamp)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (self.order_details["order_number"], self.order_details["num_customers"], self.order_details["table_number"],
                   self.order_details["chosen_package"], ', '.join(packages[self.order_details["chosen_package"]]["foods"]),
                   self.order_details["total_price"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        
        # Display receipt
        receipt = f"Order Number: {self.order_details['order_number']}\n" \
                  f"Number of Customers: {self.order_details['num_customers']}\n" \
                  f"Table Number: {self.order_details['table_number']}\n" \
                  f"Package: {self.order_details['chosen_package']}\n" \
                  f"Foods: {', '.join(packages[self.order_details['chosen_package']]['foods'])}\n" \
                  f"Total Price: Php{self.order_details['total_price']:.2f}\n" \
                  f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nThank you!"
        self.receipt_text.delete(1.0, tk.END)
        self.receipt_text.insert(tk.END, receipt)
        
        # View all orders
        conn = sqlite3.connect('samgyupsal_orders.db')
        c = conn.cursor()
        c.execute("SELECT * FROM orders")
        orders = c.fetchall()
        conn.close()
        
        if orders:
            order_window = tk.Toplevel(self.root)
            order_window.title("All Orders")
            tree = ttk.Treeview(order_window, columns=("ID", "Order #", "Customers", "Table", "Package", "Foods", "Price", "Timestamp"), show="headings")
            tree.heading("ID", text="ID")
            tree.heading("Order #", text="Order #")
            tree.heading("Customers", text="Customers")
            tree.heading("Table", text="Table")
            tree.heading("Package", text="Package")
            tree.heading("Foods", text="Foods")
            tree.heading("Price", text="Price")
            tree.heading("Timestamp", text="Timestamp")
            for order in orders:
                tree.insert("", tk.END, values=order)
            tree.pack(fill="both", expand=True)
        else:
            messagebox.showinfo("No Orders", "No orders found in the database.")
    
    def new_order(self):
        self.order_details = {"num_customers": 0, "table_number": 0, "chosen_package": "", "order_number": "", "total_price": 0.0}
        self.num_customers_entry.delete(0, tk.END)
        self.package_var.set("Basic")
        self.show_frame(self.frame1)

    def confirm_clear_database(self):
        response = messagebox.askyesno(
            "Confirm Clear Database",
            "Are you sure you want to clear all the orders from the samgyupsal_orders DB?"
        )

        if response:
            if clear_database():
                messagebox.showinfo("Success", "All orders are deleted successfully!")
            else:
                messagebox.showinfo("Error", "Failed to clear the database!")

# Run the app
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = SamgyupsalApp(root)
    root.mainloop()
