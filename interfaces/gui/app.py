"""
Campus Lost and Found System - Tkinter GUI
Alamein International University - Faculty of Computer Science & Engineering
Course: Data Structures (CSE111)

Team Members:
1. Nader Elsayed Elsadat - 24102666
2. Mohammed Ashraf Ali - 25102362
3. Ahmed Wael Abdelmuttalib - 24102110
4. Abdalla Tarek Morsy Ebrahim - 24102104
5. Mazen Essam Mohammed - 24100606
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from database.database import initialize_database
from services.found_items_service import FoundItemsService
from services.missing_items_service import MissingItemsService
from services.claims_service import ClaimsService
from services.history_service import HistoryService
from services.reports_service import ReportsService


class CampusApp:
    """Tkinter interface for the Campus Lost & Found System."""

    def __init__(self, root):
        self.root = root
        self.root.title("Campus Lost & Found System")
        self.root.geometry("1250x780")
        self.root.minsize(1050, 680)

        self.colors = {
            "dark_green": "#004D40",
            "green": "#00695C",
            "gold": "#C59A4A",
            "cream": "#F8F5EE",
            "white": "#FFFFFF",
            "text": "#26332F",
            "muted": "#7B8781",
            "border": "#E7E4DC",
            "red": "#A94442",
        }

        initialize_database()

        self.history_service = HistoryService()
        self.found_service = FoundItemsService(
            history_service=self.history_service
        )
        self.missing_service = MissingItemsService(
            found_service=self.found_service
        )
        self.claims_service = ClaimsService(
            found_service=self.found_service,
            history_service=self.history_service
        )
        self.reports_service = ReportsService(
            found_service=self.found_service
        )

        self.root.configure(bg=self.colors["cream"])
        self.setup_styles()
        self.create_layout()
        self.show_dashboard()

    # ------------------------------------------------------------------
    # Shared layout and helpers
    # ------------------------------------------------------------------
    def setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background=self.colors["white"],
            foreground=self.colors["text"],
            rowheight=32,
            fieldbackground=self.colors["white"],
            font=("Arial", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=self.colors["dark_green"],
            foreground=self.colors["white"],
            font=("Arial", 10, "bold"),
            padding=9,
        )
        style.map(
            "Treeview",
            background=[("selected", self.colors["green"])],
            foreground=[("selected", self.colors["white"])],
        )
        style.configure("TCombobox", padding=5, font=("Arial", 10))

    def create_layout(self):
        self.sidebar = tk.Frame(
            self.root, bg=self.colors["dark_green"], width=235
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="CAMPUS\nLOST & FOUND",
            bg=self.colors["dark_green"],
            fg=self.colors["white"],
            font=("Arial", 18, "bold"),
            justify="left",
        ).pack(pady=(35, 38), padx=24, anchor="w")

        navigation = [
            ("Dashboard", self.show_dashboard),
            ("Found Items", self.show_found_items),
            ("Missing Reports", self.show_missing_reports),
            ("Claims", self.show_claims),
            ("History", self.show_history),
            ("Reports", self.show_reports),
        ]
        for label, command in navigation:
            self.create_nav_button(label, command)

        tk.Label(
            self.sidebar,
            text="Campus Management System\nVersion 1.0",
            bg=self.colors["dark_green"],
            fg="#B7C9C2",
            font=("Arial", 9),
            justify="left",
        ).pack(side="bottom", pady=24, padx=20, anchor="w")

        self.main_area = tk.Frame(self.root, bg=self.colors["cream"])
        self.main_area.pack(side="right", fill="both", expand=True)

    def create_nav_button(self, label, command):
        tk.Button(
            self.sidebar,
            text=f"   {label}",
            command=command,
            bg=self.colors["dark_green"],
            fg=self.colors["white"],
            activebackground=self.colors["green"],
            activeforeground=self.colors["white"],
            font=("Arial", 11),
            relief="flat",
            anchor="w",
            padx=15,
            pady=13,
            cursor="hand2",
        ).pack(fill="x", padx=12, pady=3)

    def clear_main_area(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    def create_page_header(self, title, subtitle):
        header = tk.Frame(self.main_area, bg=self.colors["cream"])
        header.pack(fill="x", padx=33, pady=(27, 15))
        tk.Label(
            header,
            text=title,
            bg=self.colors["cream"],
            fg=self.colors["dark_green"],
            font=("Arial", 23, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text=subtitle,
            bg=self.colors["cream"],
            fg=self.colors["muted"],
            font=("Arial", 10),
        ).pack(anchor="w", pady=(5, 0))

    def make_button(self, parent, text, command, color=None):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color or self.colors["dark_green"],
            fg=self.colors["white"],
            activebackground=self.colors["green"],
            activeforeground=self.colors["white"],
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
        )

    def make_tree(self, parent, columns, widths=None):
        frame = tk.Frame(parent, bg=self.colors["white"])
        frame.pack(fill="both", expand=True, padx=30, pady=8)
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        widths = widths or {}
        for column in columns:
            tree.heading(column, text=column)
            tree.column(
                column,
                width=widths.get(column, 130),
                anchor="center",
                minwidth=60,
            )
        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        x_scroll = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        return tree

    def open_form(self, title, fields, on_submit, size="560x650"):
        """Open a reusable modal form. fields: [(label, key, widget_type, options)]."""
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry(size)
        window.minsize(480, 420)
        window.configure(bg=self.colors["cream"])
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text=title,
            bg=self.colors["cream"],
            fg=self.colors["dark_green"],
            font=("Arial", 18, "bold"),
        ).pack(anchor="w", padx=25, pady=(22, 12))

        form = tk.Frame(window, bg=self.colors["cream"])
        form.pack(fill="both", expand=True, padx=25, pady=5)
        widgets = {}

        for label, key, kind, options in fields:
            tk.Label(
                form,
                text=label,
                bg=self.colors["cream"],
                fg=self.colors["text"],
                font=("Arial", 10, "bold"),
            ).pack(anchor="w", pady=(8, 4))

            if kind == "text":
                widget = tk.Text(form, height=3, font=("Arial", 10), wrap="word")
                widget.pack(fill="x")
            elif kind == "choice":
                widget = ttk.Combobox(
                    form,
                    values=options,
                    state="readonly",
                    font=("Arial", 10),
                )
                if options:
                    widget.set(options[0])
                widget.pack(fill="x", ipady=4)
            else:
                widget = tk.Entry(form, font=("Arial", 10))
                widget.pack(fill="x", ipady=7)
            widgets[key] = (kind, widget)

        def submit():
            values = {}
            for key, (kind, widget) in widgets.items():
                if kind == "text":
                    values[key] = widget.get("1.0", "end").strip()
                else:
                    values[key] = widget.get().strip()
            try:
                if on_submit(values):
                    window.destroy()
            except Exception as exc:
                messagebox.showerror("Operation Failed", str(exc), parent=window)

        buttons = tk.Frame(window, bg=self.colors["cream"])
        buttons.pack(fill="x", padx=25, pady=20)
        self.make_button(buttons, "Save", submit).pack(side="right", padx=5)
        tk.Button(
            buttons,
            text="Cancel",
            command=window.destroy,
            bg=self.colors["border"],
            fg=self.colors["text"],
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
        ).pack(side="right", padx=5)
        return window

    def refresh_loaded_data(self):
        self.found_service.load_items()
        self.claims_service.load_pending_claims()
        self.history_service.load_history()

    # ------------------------------------------------------------------
    # Dashboard
    # ------------------------------------------------------------------
    def show_dashboard(self):
        self.clear_main_area()
        self.create_page_header(
            "Dashboard", "Welcome to Campus Lost & Found Management System"
        )
        self.refresh_loaded_data()
        summary = self.reports_service.get_status_summary()
        cards = [
            ("Found Items", summary.get("TOTAL", 0), self.colors["dark_green"]),
            ("Missing Reports", len(self.missing_service.get_all_reports()), self.colors["green"]),
            ("Pending Claims", self.claims_service.get_queue_size(), self.colors["gold"]),
            ("Returned Items", summary.get("RETURNED", 0), self.colors["dark_green"]),
        ]
        card_frame = tk.Frame(self.main_area, bg=self.colors["cream"])
        card_frame.pack(fill="x", padx=25, pady=18)
        for title, value, accent in cards:
            card = tk.Frame(
                card_frame,
                bg=self.colors["white"],
                highlightbackground=self.colors["border"],
                highlightthickness=1,
                padx=18,
                pady=20,
            )
            card.pack(side="left", fill="both", expand=True, padx=7)
            tk.Label(
                card, text=title, bg=self.colors["white"],
                fg=self.colors["muted"], font=("Arial", 10)
            ).pack(anchor="w")
            tk.Label(
                card, text=str(value), bg=self.colors["white"],
                fg=accent, font=("Arial", 25, "bold")
            ).pack(anchor="w", pady=(10, 0))

        overview = tk.Frame(self.main_area, bg=self.colors["white"], padx=25, pady=25)
        overview.pack(fill="x", padx=32, pady=20)
        tk.Label(
            overview, text="System Overview", bg=self.colors["white"],
            fg=self.colors["dark_green"], font=("Arial", 16, "bold")
        ).pack(anchor="w")
        tk.Label(
            overview,
            text=(
                "Manage found items, register missing reports, review possible matches, "
                "process ownership claims, and track every recorded activity."
            ),
            bg=self.colors["white"], fg=self.colors["muted"],
            font=("Arial", 11), wraplength=800, justify="left"
        ).pack(anchor="w", pady=12)
        self.make_button(overview, "Refresh Dashboard", self.show_dashboard, self.colors["green"]).pack(anchor="w", pady=(5, 0))

    # ------------------------------------------------------------------
    # Found items: list, search, add, status update
    # ------------------------------------------------------------------
    def show_found_items(self):
        self.clear_main_area()
        self.create_page_header("Found Items", "Register, search, and update found items.")

        toolbar = tk.Frame(self.main_area, bg=self.colors["cream"])
        toolbar.pack(fill="x", padx=30, pady=8)
        search_field = tk.StringVar(value="All Fields")
        field_box = ttk.Combobox(
            toolbar,
            textvariable=search_field,
            values=["All Fields", "Item ID", "Category", "Date Found", "Location", "Description"],
            state="readonly",
            width=13,
        )
        field_box.pack(side="left", padx=(0, 6))
        search_var = tk.StringVar()
        search_entry = tk.Entry(toolbar, textvariable=search_var, font=("Arial", 10), width=24)
        search_entry.pack(side="left", ipady=7)
        stored_only_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            toolbar,
            text="Stored only",
            variable=stored_only_var,
            bg=self.colors["cream"],
            fg=self.colors["text"],
            activebackground=self.colors["cream"],
            font=("Arial", 9),
        ).pack(side="left", padx=(6, 0))

        tree = self.make_tree(
            self.main_area,
            ("ID", "Name", "Category", "Date Found", "Location", "Status", "Description"),
            {"ID": 60, "Name": 135, "Category": 115, "Date Found": 100, "Location": 120, "Status": 95, "Description": 200},
        )

        def load_items(items=None):
            tree.delete(*tree.get_children())
            if items is None:
                items = self.found_service.get_all_items()
            for item in items:
                tree.insert("", "end", values=(
                    item.item_id, item.name, item.category,
                    item.date_found, item.location_found, item.status, item.description
                ))

        def search_items():
            keyword = search_var.get().strip()
            status_filter = "STORED" if stored_only_var.get() else None
            mode = search_field.get()

            if not keyword:
                items = self.found_service.search_stored_items(status=status_filter)
                load_items(items)
                return

            if mode == "Item ID":
                if not keyword.isdigit():
                    messagebox.showwarning("Invalid ID", "Please enter a numeric Item ID.")
                    return
                item = self.found_service.search_item(int(keyword))
                if item and (status_filter is None or item.status == status_filter):
                    load_items([item])
                else:
                    load_items([])
            elif mode == "Category":
                load_items(self.found_service.search_stored_items(category=keyword, status=status_filter))
            elif mode == "Date Found":
                load_items(self.found_service.search_stored_items(date_found=keyword, status=status_filter))
            elif mode == "Location":
                load_items(self.found_service.search_stored_items(location=keyword, status=status_filter))
            elif mode == "Description":
                load_items(self.found_service.search_stored_items(description=keyword, status=status_filter))
            else:
                load_items(self.found_service.search_by_keyword(keyword, status=status_filter))

        self.make_button(toolbar, "Search", search_items).pack(side="left", padx=7)
        self.make_button(toolbar, "Show All", lambda: (search_var.set(""), stored_only_var.set(False), load_items()), self.colors["gold"]).pack(side="left", padx=4)
        self.make_button(toolbar, "+ Add New Item", self.add_found_item).pack(side="right", padx=4)
        self.make_button(toolbar, "Update Status", lambda: self.update_item_status(tree)).pack(side="right", padx=4)
        load_items()

    def add_found_item(self):
        fields = [
            ("Item name *", "name", "entry", None),
            ("Description *", "description", "text", None),
            ("Category *", "category", "entry", None),
            ("Date found (YYYY-MM-DD) *", "date_found", "entry", None),
            ("Location found *", "location_found", "entry", None),
            ("Stored by (optional)", "stored_by", "entry", None),
        ]

        def save(values):
            required = ["name", "description", "category", "date_found", "location_found"]
            if any(not values.get(key) for key in required):
                messagebox.showwarning("Missing Information", "Please fill in all required fields.")
                return False
            self.found_service.add_item(
                values["name"], values["description"], values["category"],
                values["date_found"], values["location_found"],
                values["stored_by"] or None,
            )
            self.refresh_loaded_data()
            messagebox.showinfo("Success", "Found item was added successfully.")
            self.show_found_items()
            return True

        self.open_form("Add Found Item", fields, save, "560x690")

    def update_item_status(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Select an item first.")
            return
        values = tree.item(selected[0], "values")
        item_id = int(values[0])
        current_status = str(values[5])
        allowed_statuses = self.found_service.get_allowed_transitions(current_status)
        if not allowed_statuses:
            messagebox.showinfo(
                "No Transitions Available",
                f"Item #{item_id} is {current_status} and cannot be updated further."
            )
            return
        fields = [
            (f"New status (from {current_status})", "status", "choice", allowed_statuses),
            ("Details / reason (optional)", "details", "text", None),
        ]

        def save(data):
            if data["status"] == current_status:
                messagebox.showinfo("No Change", "The item already has this status.")
                return False
            self.found_service.update_status(item_id, data["status"], data["details"] or None)
            self.refresh_loaded_data()
            messagebox.showinfo("Success", f"Item #{item_id} status updated to {data['status']}.")
            self.show_found_items()
            return True

        self.open_form(f"Update Item #{item_id}", fields, save, "520x430")

    # ------------------------------------------------------------------
    # Missing reports: list, add, and matching suggestions
    # ------------------------------------------------------------------
    def show_missing_reports(self):
        self.clear_main_area()
        self.create_page_header("Missing Reports", "Register lost items and check possible matches.")

        toolbar = tk.Frame(self.main_area, bg=self.colors["cream"])
        toolbar.pack(fill="x", padx=30, pady=8)
        search_var = tk.StringVar()
        tk.Entry(toolbar, textvariable=search_var, font=("Arial", 10), width=30).pack(side="left", ipady=7)

        tree = self.make_tree(
            self.main_area,
            ("ID", "Student", "Item Name", "Category", "Date Lost", "Location"),
            {"ID": 60, "Student": 130, "Item Name": 150, "Category": 120},
        )

        def load_reports(reports=None):
            tree.delete(*tree.get_children())
            if reports is None:
                reports = self.missing_service.get_all_reports()
            for report in reports:
                tree.insert("", "end", values=(
                    report.report_id, report.student_name, report.item_name,
                    report.category, report.date_lost, report.location_lost
                ))

        def search_reports():
            keyword = search_var.get().strip()
            load_reports(self.missing_service.search_reports(keyword) if keyword else None)

        self.make_button(toolbar, "Search", search_reports).pack(side="left", padx=7)
        self.make_button(toolbar, "Show All", lambda: (search_var.set(""), load_reports()), self.colors["gold"]).pack(side="left", padx=4)
        self.make_button(toolbar, "+ Add Missing Report", self.add_missing_report).pack(side="right", padx=4)
        self.make_button(toolbar, "Find Matches", lambda: self.show_report_matches(tree)).pack(side="right", padx=4)
        load_reports()

    def add_missing_report(self):
        fields = [
            ("Student name *", "student_name", "entry", None),
            ("Missing item name *", "item_name", "entry", None),
            ("Description *", "description", "text", None),
            ("Category *", "category", "entry", None),
            ("Date lost (YYYY-MM-DD) *", "date_lost", "entry", None),
            ("Location lost *", "location_lost", "entry", None),
        ]

        def save(values):
            required = ["student_name", "item_name", "description", "category", "date_lost", "location_lost"]
            if any(not values.get(key) for key in required):
                messagebox.showwarning("Missing Information", "Please fill in all required fields.")
                return False
            self.missing_service.add_report(
                values["student_name"], values["item_name"], values["description"],
                values["category"], values["date_lost"], values["location_lost"],
            )
            messagebox.showinfo("Success", "Missing report was added successfully.")
            self.show_missing_reports()
            return True

        self.open_form("Add Missing Report", fields, save, "560x700")

    def show_report_matches(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Select a missing report first.")
            return
        report_id = int(tree.item(selected[0], "values")[0])
        matches = self.missing_service.find_possible_matches(report_id)

        window = tk.Toplevel(self.root)
        window.title(f"Possible Matches - Report #{report_id}")
        window.geometry("850x480")
        window.configure(bg=self.colors["cream"])
        window.transient(self.root)
        tk.Label(
            window, text=f"Possible Matches for Report #{report_id}",
            bg=self.colors["cream"], fg=self.colors["dark_green"],
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=22, pady=18)
        columns = ("Item ID", "Name", "Category", "Location", "Status", "Match Score")
        result_tree = self.make_tree(window, columns, {"Item ID": 75, "Match Score": 100})
        if not matches:
            tk.Label(
                window, text="No possible matches were found.",
                bg=self.colors["cream"], fg=self.colors["muted"],
                font=("Arial", 11)
            ).pack(pady=8)
        else:
            for match in matches:
                item, score = match
                result_tree.insert("", "end", values=(
                    item.item_id, item.name, item.category,
                    item.location_found, item.status, score
                ))

    # ------------------------------------------------------------------
    # Claims: submit, view FIFO queue, approve/reject
    # ------------------------------------------------------------------
    def show_claims(self):
        self.clear_main_area()
        self.create_page_header("Claims Management", "Submit ownership claims and process them in FIFO order.")

        toolbar = tk.Frame(self.main_area, bg=self.colors["cream"])
        toolbar.pack(fill="x", padx=30, pady=8)
        pending_label = tk.Label(
            toolbar,
            text=f"Pending Claims: {self.claims_service.get_queue_size()}",
            bg=self.colors["cream"], fg=self.colors["dark_green"],
            font=("Arial", 11, "bold"),
        )
        pending_label.pack(side="left")
        self.make_button(toolbar, "+ Submit Claim", self.submit_claim).pack(side="right", padx=4)
        self.make_button(toolbar, "Refresh", self.show_claims, self.colors["gold"]).pack(side="right", padx=4)

        tree = self.make_tree(
            self.main_area,
            ("Claim ID", "Item ID", "Student", "Identifying Details", "Claim Date", "Status"),
            {"Claim ID": 80, "Item ID": 70, "Student": 120, "Identifying Details": 230},
        )

        def load_claims():
            tree.delete(*tree.get_children())
            for claim in self.claims_service.get_pending_claims():
                tree.insert("", "end", values=(
                    claim.claim_id, claim.item_id, claim.student_name,
                    claim.identifying_details, claim.claim_date, claim.status
                ))
            pending_label.config(text=f"Pending Claims: {self.claims_service.get_queue_size()}")

        def process_claim(verified):
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Select the next pending claim first.")
                return
            selected_id = int(tree.item(selected[0], "values")[0])
            next_claim = self.claims_service.get_next_claim()
            if next_claim is None:
                messagebox.showinfo("Queue Empty", "There are no pending claims.")
                load_claims()
                return
            if int(next_claim.claim_id) != selected_id:
                messagebox.showwarning(
                    "FIFO Queue",
                    "Claims must be processed in FIFO order. Select the first pending claim.",
                )
                return
            verified_by = simpledialog.askstring(
                "Staff Verification",
                "Enter the verifying staff member's name:",
                parent=self.root,
            )
            if not verified_by or not verified_by.strip():
                messagebox.showwarning("Cancelled", "A verifier name is required to process a claim.")
                return
            try:
                result = self.claims_service.process_next_claim(
                    verified=verified, verified_by=verified_by.strip()
                )
            except Exception as exc:
                messagebox.showerror("Operation Failed", str(exc))
                return
            if result:
                status = "APPROVED" if verified else "REJECTED"
                extra = (
                    "\nThe item is now CLAIMED. Mark it RETURNED in Found Items after handover."
                    if verified else ""
                )
                messagebox.showinfo("Claim Processed", f"Claim #{result.claim_id} was {status}.{extra}")
            self.refresh_loaded_data()
            load_claims()

        actions = tk.Frame(self.main_area, bg=self.colors["cream"])
        actions.pack(fill="x", padx=30, pady=12)
        self.make_button(actions, "Approve First Claim", lambda: process_claim(True)).pack(side="right", padx=5)
        self.make_button(actions, "Reject First Claim", lambda: process_claim(False), self.colors["red"]).pack(side="right", padx=5)
        load_claims()

    def submit_claim(self):
        available_items = [item for item in self.found_service.get_all_items() if item.status == "STORED"]
        if not available_items:
            messagebox.showinfo("No Available Items", "There are no stored items available for a claim.")
            return
        item_options = [f"{item.item_id} - {item.name}" for item in available_items]
        fields = [
            ("Found item *", "item", "choice", item_options),
            ("Student name *", "student_name", "entry", None),
            ("Identifying details *", "details", "text", None),
        ]

        def save(values):
            if not values["student_name"] or not values["details"] or not values["item"]:
                messagebox.showwarning("Missing Information", "Please complete all fields.")
                return False
            item_id = int(values["item"].split(" - ", 1)[0])
            self.claims_service.submit_claim(item_id, values["student_name"], values["details"])
            self.claims_service.load_pending_claims()
            messagebox.showinfo("Claim Submitted", "The ownership claim was added to the pending queue.")
            self.show_claims()
            return True

        self.open_form("Submit Ownership Claim", fields, save, "560x480")

    # ------------------------------------------------------------------
    # History
    # ------------------------------------------------------------------
    def show_history(self):
        self.clear_main_area()
        self.create_page_header("Item History", "Track claim and status history using the custom Linked List.")

        toolbar = tk.Frame(self.main_area, bg=self.colors["cream"])
        toolbar.pack(fill="x", padx=30, pady=8)
        tk.Label(
            toolbar, text="Filter by Item ID:", bg=self.colors["cream"],
            fg=self.colors["text"], font=("Arial", 10, "bold")
        ).pack(side="left", padx=(0, 6))
        item_filter_var = tk.StringVar()
        tk.Entry(toolbar, textvariable=item_filter_var, font=("Arial", 10), width=14).pack(side="left", ipady=5)

        summary_label = tk.Label(
            toolbar, text="", bg=self.colors["cream"],
            fg=self.colors["dark_green"], font=("Arial", 10, "bold")
        )
        summary_label.pack(side="right", padx=(10, 0))

        tree = self.make_tree(
            self.main_area,
            ("Event ID", "Item ID", "Action", "Old Status", "New Status", "Date", "Details"),
            {"Event ID": 75, "Item ID": 75, "Action": 130, "Details": 240},
        )

        def load_history(item_id=None):
            tree.delete(*tree.get_children())
            if item_id is None:
                events = self.history_service.get_all_history()
            else:
                events = self.history_service.get_item_history(item_id)
            for event in events:
                tree.insert("", "end", values=(
                    event.event_id, event.item_id, event.action,
                    event.old_status or "-", event.new_status or "-",
                    event.event_date, event.details or "-",
                ))
            summary_label.config(text=f"Showing {len(events)} Event(s)")

        def filter_history():
            raw = item_filter_var.get().strip()
            if not raw:
                load_history()
                return
            if not raw.isdigit():
                messagebox.showwarning("Invalid ID", "Please enter a numeric Item ID.")
                return
            load_history(int(raw))

        self.make_button(toolbar, "Filter", filter_history).pack(side="left", padx=6)
        self.make_button(toolbar, "Show All", lambda: (item_filter_var.set(""), load_history()), self.colors["gold"]).pack(side="left", padx=4)
        load_history()

    # ------------------------------------------------------------------
    # Reports
    # ------------------------------------------------------------------
    def show_reports(self):
        self.clear_main_area()
        self.create_page_header("System Reports", "Statistics and unresolved found items (sorted via Merge Sort).")
        self.reports_service.found_service.load_items()
        summary = self.reports_service.get_status_summary()

        cards_frame = tk.Frame(self.main_area, bg=self.colors["cream"])
        cards_frame.pack(fill="x", padx=24, pady=8)
        cards = [
            ("Total Items", summary.get("TOTAL", 0)),
            ("Stored", summary.get("STORED", 0)),
            ("Claimed", summary.get("CLAIMED", 0)),
            ("Returned", summary.get("RETURNED", 0)),
            ("Disposed", summary.get("DISPOSED", 0)),
            ("Unresolved", summary.get("UNRESOLVED", 0)),
        ]
        for index, (label, value) in enumerate(cards):
            card = tk.Frame(cards_frame, bg=self.colors["white"], padx=10, pady=12)
            card.grid(row=0, column=index, padx=4, sticky="nsew")
            cards_frame.grid_columnconfigure(index, weight=1)
            tk.Label(card, text=label, bg=self.colors["white"], fg=self.colors["muted"], font=("Arial", 9)).pack()
            tk.Label(card, text=str(value), bg=self.colors["white"], fg=self.colors["dark_green"], font=("Arial", 18, "bold")).pack(pady=(5, 0))

        controls = tk.Frame(self.main_area, bg=self.colors["cream"])
        controls.pack(fill="x", padx=30, pady=(15, 3))
        tk.Label(controls, text="Scope:", bg=self.colors["cream"], fg=self.colors["text"], font=("Arial", 10, "bold")).pack(side="left", padx=(0, 6))
        scope_var = tk.StringVar(value="All Unresolved (STORED & CLAIMED)")
        scope_box = ttk.Combobox(
            controls, textvariable=scope_var,
            values=["Unclaimed Only (STORED)", "All Unresolved (STORED & CLAIMED)"],
            state="readonly", width=30,
        )
        scope_box.pack(side="left", padx=(0, 14))
        tk.Label(controls, text="Sort by:", bg=self.colors["cream"], fg=self.colors["text"], font=("Arial", 10, "bold")).pack(side="left", padx=(0, 6))
        sort_var = tk.StringVar(value="date_found")
        sort_box = ttk.Combobox(controls, textvariable=sort_var, values=["date_found", "category"], state="readonly", width=15)
        sort_box.pack(side="left")

        tree = self.make_tree(
            self.main_area,
            ("Item ID", "Name", "Category", "Date Found", "Location", "Status"),
            {"Item ID": 75, "Name": 150, "Category": 130, "Status": 110},
        )

        def load_unresolved():
            tree.delete(*tree.get_children())
            include_claimed = scope_var.get() != "Unclaimed Only (STORED)"
            for item in self.reports_service.get_unresolved_items(
                sort_by=sort_var.get(), include_claimed=include_claimed
            ):
                tree.insert("", "end", values=(
                    item.item_id, item.name, item.category,
                    item.date_found, item.location_found, item.status,
                ))

        sort_box.bind("<<ComboboxSelected>>", lambda _event: load_unresolved())
        scope_box.bind("<<ComboboxSelected>>", lambda _event: load_unresolved())
        self.make_button(controls, "Refresh", self.show_reports, self.colors["gold"]).pack(side="right")
        load_unresolved()


def run_app():
    root = tk.Tk()
    CampusApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()
