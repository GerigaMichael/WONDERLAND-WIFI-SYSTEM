import tkinter as tk
from tkinter import ttk, messagebox, font, filedialog
import hashlib
import json
import os
from datetime import datetime, timedelta
import shutil
import sys

# Configuration
AGENT_NUMBER = "+211928600867"  # Hidden in UI
ADMIN_CREDENTIALS = {"username": "admin", "password": "Admin@Secure123"}
USER_DATA_FILE = "users.json"
TRANSACTION_FILE = "transactions.json"
BACKUP_FOLDER = "backups"

# Modern Color Scheme
COLORS = {
    "primary": "#3498db",
    "secondary": "#2ecc71",
    "accent": "#e74c3c",
    "background": "#ecf0f1",
    "text": "#2c3e50",
    "panel_bg": "#ffffff",
    "border": "#bdc3c7"
}

class AuthSystem:
    @staticmethod
    def load_users():
        try:
            with open(USER_DATA_FILE, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    @staticmethod
    def save_users(users):
        with open(USER_DATA_FILE, 'w') as f:
            json.dump(users, f, indent=2)

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

class WiFiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Wonderland WiFi Management")
        self.geometry("1200x800")
        self.configure(bg=COLORS['background'])
        self.plans = {
            "2 Hours": {"price": 1000, "duration": 2},
            "4 Hours": {"price": 2000, "duration": 4},
            "6 Hours": {"price": 3000, "duration": 6}
        }
        self.current_user = None
        self.custom_font = font.Font(family="Helvetica", size=12)
        self.create_widgets()
        self.style_components()

    def style_components(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TFrame', background=COLORS['background'])
        style.configure('TLabel', background=COLORS['background'], foreground=COLORS['text'], font=self.custom_font)
        style.configure('TButton', background=COLORS['secondary'], foreground='white', 
                      font=('Helvetica', 10, 'bold'), borderwidth=0, padding=10)
        style.map('TButton', background=[('active', COLORS['primary']), ('!disabled', COLORS['secondary'])])
        style.configure('TRadiobutton', background=COLORS['background'], font=self.custom_font)
        style.configure('Treeview', font=('Helvetica', 10), rowheight=25, 
                       fieldbackground=COLORS['panel_bg'], borderwidth=0)
        style.configure('Treeview.Heading', font=('Helvetica', 12, 'bold'), 
                       background=COLORS['primary'], foreground='white')
        style.configure('Card.TFrame', background=COLORS['panel_bg'], borderwidth=1, relief='raised')

    def create_widgets(self):
        self.login_frame = ttk.Frame(self)
        self.create_login_form()
        
        self.user_frame = ttk.Frame(self)
        self.create_user_dashboard()
        
        self.admin_login_frame = ttk.Frame(self)
        self.admin_panel_frame = ttk.Frame(self)
        self.create_admin_interface()

        self.show_login()

    def create_login_form(self):
        container = ttk.Frame(self.login_frame, style='Card.TFrame', padding=40)
        container.place(relx=0.5, rely=0.5, anchor='center')

        ttk.Label(container, text="WONDERLAND WIFI", font=('Helvetica', 24, 'bold'),
                foreground=COLORS['primary']).grid(row=0, column=0, columnspan=2, pady=20)

        ttk.Label(container, text="Username:").grid(row=1, column=0, padx=10, pady=10, sticky='e')
        self.username_entry = ttk.Entry(container, width=25, font=self.custom_font)
        self.username_entry.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(container, text="Password:").grid(row=2, column=0, padx=10, pady=10, sticky='e')
        self.password_entry = ttk.Entry(container, show="*", width=25, font=self.custom_font)
        self.password_entry.grid(row=2, column=1, padx=10, pady=10)

        btn_frame = ttk.Frame(container)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)

        ttk.Button(btn_frame, text="Login", command=self.user_login).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Register", command=self.show_register).grid(row=0, column=1, padx=10)
        ttk.Button(btn_frame, text="Admin Login", command=self.show_admin_login).grid(row=0, column=2, padx=10)

    def create_user_dashboard(self):
        # Header
        header = ttk.Frame(self.user_frame, style='Card.TFrame', padding=20)
        header.pack(fill='x', padx=20, pady=20)
        
        self.balance_label = ttk.Label(header, text="", font=('Helvetica', 18, 'bold'),
                                     foreground=COLORS['primary'])
        self.balance_label.pack(side='left')
        
        buttons_frame = ttk.Frame(header)
        buttons_frame.pack(side='right')
        
        ttk.Button(buttons_frame, text="View Time", command=self.view_time_duration).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Logout", command=self.logout).pack(side='left', padx=5)

        # Plans Dashboard
        main_frame = ttk.Frame(self.user_frame)
        main_frame.pack(pady=20, padx=20, fill='both', expand=True)

        ttk.Label(main_frame, text="Available Plans", font=('Helvetica', 20, 'bold'),
                foreground=COLORS['primary']).pack(pady=20)

        self.plan_var = tk.StringVar()
        plans_container = ttk.Frame(main_frame)
        plans_container.pack(pady=20)

        for i, (plan, details) in enumerate(self.plans.items()):
            card = ttk.Frame(plans_container, style='Card.TFrame', padding=20)
            card.grid(row=0, column=i, padx=20, sticky='nsew')
            
            ttk.Label(card, text=plan, font=('Helvetica', 16, 'bold'),
                    foreground=COLORS['primary']).pack()
            ttk.Label(card, text=f"{details['price']} SSP\n{details['duration']} hours",
                    font=('Helvetica', 14)).pack(pady=10)
            ttk.Radiobutton(card, text="Select", variable=self.plan_var, 
                          value=plan).pack()

        ttk.Button(main_frame, text="Purchase Selected Plan", 
                 command=self.purchase_plan).pack(pady=20)

    def create_admin_interface(self):
        # Admin Login
        login_container = ttk.Frame(self.admin_login_frame, style='Card.TFrame', padding=40)
        login_container.place(relx=0.5, rely=0.5, anchor='center')

        ttk.Label(login_container, text="Admin Login", font=('Helvetica', 20, 'bold'),
                foreground=COLORS['primary']).grid(row=0, column=0, columnspan=2, pady=20)

        ttk.Label(login_container, text="Username:").grid(row=1, column=0, padx=10, pady=10, sticky='e')
        self.admin_user_entry = ttk.Entry(login_container, width=25)
        self.admin_user_entry.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(login_container, text="Password:").grid(row=2, column=0, padx=10, pady=10, sticky='e')
        self.admin_pass_entry = ttk.Entry(login_container, show="*", width=25)
        self.admin_pass_entry.grid(row=2, column=1, padx=10, pady=10)

        ttk.Button(login_container, text="Login", command=self.admin_login).grid(row=3, column=0, columnspan=2, pady=20)

        # Admin Panel
        notebook = ttk.Notebook(self.admin_panel_frame)
        notebook.pack(fill='both', expand=True, padx=20, pady=20)

        # Users Tab
        users_frame = ttk.Frame(notebook)
        notebook.add(users_frame, text="Users")
        self.user_tree = ttk.Treeview(users_frame, columns=("Username", "Balance", "Active Subs"), show="headings")
        self.user_tree.heading("Username", text="Username")
        self.user_tree.heading("Balance", text="Balance")
        self.user_tree.heading("Active Subs", text="Active Subs")
        self.user_tree.pack(fill='both', expand=True, padx=10, pady=10)

        # Transactions Tab
        trans_frame = ttk.Frame(notebook)
        notebook.add(trans_frame, text="Transactions")
        self.transaction_tree = ttk.Treeview(trans_frame, columns=("User", "Plan", "Amount", "Agent", "Date"), show="headings")
        for col in ("User", "Plan", "Amount", "Agent", "Date"):
            self.transaction_tree.heading(col, text=col)
        self.transaction_tree.pack(fill='both', expand=True, padx=10, pady=10)

        # Admin buttons
        admin_buttons = ttk.Frame(self.admin_panel_frame)
        admin_buttons.pack(side='bottom', fill='x', padx=20, pady=10)
        
        ttk.Button(admin_buttons, text="View All Users", command=self.view_users).pack(side='left', padx=10)
        ttk.Button(admin_buttons, text="Backup Data", command=self.backup_data).pack(side='left', padx=10)
        ttk.Button(admin_buttons, text="Restore Data", command=self.restore_data).pack(side='left', padx=10)
        ttk.Button(admin_buttons, text="Logout", command=self.logout).pack(side='right', padx=10)

    def view_users(self):
        users_window = tk.Toplevel(self)
        users_window.title("All Users")
        users_window.geometry("600x400")
        users_window.configure(bg=COLORS['background'])
        
        container = ttk.Frame(users_window, style='Card.TFrame', padding=20)
        container.pack(fill='both', expand=True, padx=20, pady=20)
        
        columns = ("Username", "Balance", "Active Plans")
        user_list = ttk.Treeview(container, columns=columns, show="headings")
        
        for col in columns:
            user_list.heading(col, text=col)
            user_list.column(col, width=150)
        
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=user_list.yview)
        user_list.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        user_list.pack(side='left', fill='both', expand=True)
        
        users = AuthSystem.load_users()
        for username, data in users.items():
            active_plans = 0
            for sub in data.get('subscriptions', []):
                if datetime.now() < datetime.fromisoformat(sub['end']):
                    active_plans += 1
            
            user_list.insert("", "end", values=(username, data['balance'], active_plans))

    def view_time_duration(self):
        if not self.current_user:
            return
            
        users = AuthSystem.load_users()
        user_data = users.get(self.current_user, {})
        subscriptions = user_data.get('subscriptions', [])
        
        active_subs = []
        for sub in subscriptions:
            end_time = datetime.fromisoformat(sub['end'])
            if datetime.now() < end_time:
                remaining = end_time - datetime.now()
                hours, remainder = divmod(remaining.seconds, 3600)
                minutes, _ = divmod(remainder, 60)
                active_subs.append({
                    'plan': sub['plan'],
                    'end': end_time.strftime('%Y-%m-%d %H:%M'),
                    'remaining': f"{hours}h {minutes}m"
                })
        
        time_window = tk.Toplevel(self)
        time_window.title("Your Active WiFi Plans")
        time_window.geometry("500x300")
        time_window.configure(bg=COLORS['background'])
        
        container = ttk.Frame(time_window, style='Card.TFrame', padding=20)
        container.pack(fill='both', expand=True, padx=20, pady=20)
        
        if not active_subs:
            ttk.Label(container, text="You have no active WiFi plans", 
                    font=('Helvetica', 14)).pack(pady=20)
        else:
            ttk.Label(container, text="Your Active WiFi Plans", 
                    font=('Helvetica', 16, 'bold')).pack(pady=10)
            
            columns = ("Plan", "Expires At", "Time Remaining")
            plan_list = ttk.Treeview(container, columns=columns, show="headings")
            
            for col in columns:
                plan_list.heading(col, text=col)
            
            scrollbar = ttk.Scrollbar(container, orient="vertical", command=plan_list.yview)
            plan_list.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side='right', fill='y')
            plan_list.pack(side='left', fill='both', expand=True)
            
            for sub in active_subs:
                plan_list.insert("", "end", values=(
                    sub['plan'], sub['end'], sub['remaining']
                ))

    def user_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        users = AuthSystem.load_users()

        if username in users and users[username]['password'] == AuthSystem.hash_password(password):
            self.current_user = username
            self.update_user_dashboard()
            self.show_user_dashboard()
        else:
            messagebox.showerror("Error", "Invalid credentials")

    def show_register(self):
        RegisterDialog(self)

    def show_admin_login(self):
        self.hide_all_frames()
        self.admin_login_frame.pack(fill='both', expand=True)

    def admin_login(self):
        username = self.admin_user_entry.get()
        password = self.admin_pass_entry.get()
        
        if username == ADMIN_CREDENTIALS['username'] and password == ADMIN_CREDENTIALS['password']:
            self.load_admin_data()
            self.show_admin_panel()
        else:
            messagebox.showerror("Error", "Invalid admin credentials")

    def load_admin_data(self):
        self.user_tree.delete(*self.user_tree.get_children())
        users = AuthSystem.load_users()
        for user, data in users.items():
            subscriptions = data.get('subscriptions', [])
            active_subs = len([s for s in subscriptions 
                             if datetime.now() < datetime.fromisoformat(s['end'])])
            self.user_tree.insert("", "end", values=(user, data['balance'], active_subs))

        self.transaction_tree.delete(*self.transaction_tree.get_children())
        try:
            with open(TRANSACTION_FILE, 'r') as f:
                transactions = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            transactions = []
        
        for trans in transactions:
            self.transaction_tree.insert("", "end", values=(
                trans['user'], trans['plan'], trans['amount'], 
                "*****", trans['date']))

    def purchase_plan(self):
        selected_plan = self.plan_var.get()
        if not selected_plan:
            messagebox.showwarning("Warning", "Please select a plan")
            return

        price = self.plans[selected_plan]['price']
        duration = self.plans[selected_plan]['duration']
        users = AuthSystem.load_users()
        
        if users[self.current_user]['balance'] < price:
            messagebox.showerror("Error", "Insufficient balance")
            return

        users[self.current_user]['balance'] -= price
        AuthSystem.save_users(users)

        transaction = {
            'user': self.current_user,
            'plan': selected_plan,
            'amount': price,
            'agent': AGENT_NUMBER,
            'date': datetime.now().isoformat()
        }
        
        try:
            with open(TRANSACTION_FILE, 'r+') as f:
                transactions = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            transactions = []
        
        transactions.append(transaction)
        with open(TRANSACTION_FILE, 'w') as f:
            json.dump(transactions, f, indent=2)

        start_time = datetime.now()
        end_time = start_time + timedelta(hours=duration)
        users[self.current_user].setdefault('subscriptions', []).append({
            'plan': selected_plan,
            'start': start_time.isoformat(),
            'end': end_time.isoformat()
        })
        AuthSystem.save_users(users)

        messagebox.showinfo("Success", f"Purchased {selected_plan} plan!\nExpires at {end_time.strftime('%Y-%m-%d %H:%M')}")
        self.update_user_dashboard()

    def update_user_dashboard(self):
        users = AuthSystem.load_users()
        balance = users[self.current_user]['balance']
        self.balance_label.config(text=f"Balance: {balance} SSP")

    def logout(self):
        self.current_user = None
        self.show_login()

    def hide_all_frames(self):
        for frame in [self.login_frame, self.user_frame, 
                     self.admin_login_frame, self.admin_panel_frame]:
            frame.pack_forget()

    def show_login(self):
        self.hide_all_frames()
        self.login_frame.pack(fill='both', expand=True)

    def show_user_dashboard(self):
        self.hide_all_frames()
        self.user_frame.pack(fill='both', expand=True)

    def show_admin_panel(self):
        self.hide_all_frames()
        self.admin_panel_frame.pack(fill='both', expand=True)

    def backup_data(self):
        if not os.path.exists(BACKUP_FOLDER):
            os.makedirs(BACKUP_FOLDER)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"backup_{timestamp}.zip"
        backup_path = os.path.join(BACKUP_FOLDER, backup_file)
        
        try:
            shutil.make_archive(backup_path[:-4], 'zip', '.', (USER_DATA_FILE, TRANSACTION_FILE))
            messagebox.showinfo("Backup", f"Data backed up successfully to {backup_file}")
        except Exception as e:
            messagebox.showerror("Backup Error", f"Failed to create backup: {str(e)}")

    def restore_data(self):
        backup_file = filedialog.askopenfilename(
            initialdir=BACKUP_FOLDER,
            title="Select Backup File",
            filetypes=(("ZIP files", "*.zip"), ("All files", "*.*"))
        )
        
        if backup_file:
            try:
                shutil.unpack_archive(backup_file, '.', 'zip')
                messagebox.showinfo("Restore", "Data restored successfully")
                self.load_admin_data()  # Refresh admin panel data
            except Exception as e:
                messagebox.showerror("Restore Error", f"Failed to restore data: {str(e)}")

class RegisterDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Register New User")
        self.geometry("400x300")
        self.configure(background=COLORS['background'])
        
        container = ttk.Frame(self, style='Card.TFrame', padding=30)
        container.pack(pady=20, padx=20)
        
        ttk.Label(container, text="New User Registration", 
                font=('Helvetica', 16)).grid(row=0, column=0, columnspan=2, pady=10)

        ttk.Label(container, text="Username:").grid(row=1, column=0, padx=5, pady=5)
        self.username = ttk.Entry(container)
        self.username.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(container, text="Password:").grid(row=2, column=0, padx=5, pady=5)
        self.password = ttk.Entry(container, show="*")
        self.password.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(container, text="Initial Deposit:").grid(row=3, column=0, padx=5, pady=5)
        self.balance = ttk.Entry(container)
        self.balance.grid(row=3, column=1, padx=5, pady=5)

        btn_frame = ttk.Frame(container)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Register", command=self.register).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side='left', padx=5)

    def register(self):
        username = self.username.get()
        password = self.password.get()
        balance = self.balance.get()

        if not all([username, password, balance]):
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            balance = int(balance)
        except ValueError:
            messagebox.showerror("Error", "Invalid balance amount")
            return

        users = AuthSystem.load_users()
        if username in users:
            messagebox.showerror("Error", "Username already exists")
            return

        users[username] = {
            'password': AuthSystem.hash_password(password),
            'balance': balance,
            'subscriptions': []
        }
        AuthSystem.save_users(users)
        messagebox.showinfo("Success", "Registration successful")
        self.destroy()

if __name__ == "__main__":
    app = WiFiApp()
    app.mainloop()