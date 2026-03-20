"""
📘 Personal Study Planner - Tkinter Version
A multi-page study task management application
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

# ─────────────────────────────────────────────
#  DATA & CONSTANTS
# ─────────────────────────────────────────────

TASKS_FILE = "study_tasks.json"

priority_order = {"High": 1, "Medium": 2, "Low": 3}

COLORS = {
    "bg_dark":     "#1e1e2e",
    "bg_card":     "#2a2a3e",
    "bg_input":    "#313150",
    "accent":      "#7c6af7",
    "accent2":     "#56cfb2",
    "danger":      "#f87171",
    "warning":     "#fbbf24",
    "success":     "#34d399",
    "text":        "#e2e8f0",
    "text_muted":  "#94a3b8",
    "border":      "#3d3d5c",
    "high":        "#f87171",
    "medium":      "#fbbf24",
    "low":         "#34d399",
    "pending":     "#fbbf24",
    "completed":   "#34d399",
    "overdue":     "#f87171",
}

FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_H2     = ("Segoe UI", 14, "bold")
FONT_H3     = ("Segoe UI", 12, "bold")
FONT_BODY   = ("Segoe UI", 11)
FONT_SMALL  = ("Segoe UI", 9)
FONT_BTN    = ("Segoe UI", 10, "bold")

# ─────────────────────────────────────────────
#  TASK MANAGEMENT MODULE
# ─────────────────────────────────────────────

def load_tasks():
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)

def validate_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def is_overdue(deadline_str):
    try:
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
        return deadline.date() < datetime.today().date()
    except Exception:
        return False

def days_until(deadline_str):
    try:
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
        delta = (deadline.date() - datetime.today().date()).days
        return delta
    except Exception:
        return None

def sort_tasks(tasks):
    return sorted(
        tasks,
        key=lambda t: (
            priority_order.get(t["priority"], 99),
            t["deadline"]
        )
    )

def get_stats(tasks):
    total     = len(tasks)
    completed = sum(1 for t in tasks if t["status"] == "Completed")
    pending   = sum(1 for t in tasks if t["status"] == "Pending")
    overdue   = sum(1 for t in tasks if t["status"] == "Pending" and is_overdue(t["deadline"]))
    high      = sum(1 for t in tasks if t["priority"] == "High" and t["status"] == "Pending")
    return dict(total=total, completed=completed, pending=pending, overdue=overdue, high=high)


# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────

class StudyPlannerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("📘 Personal Study Planner")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=COLORS["bg_dark"])
        self.tasks = load_tasks()
        self.current_page = None

        self._build_layout()
        self.show_page("dashboard")

    # ── Layout skeleton ──────────────────────
    def _build_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self, bg=COLORS["bg_card"], width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Main content area
        self.content = tk.Frame(self, bg=COLORS["bg_dark"])
        self.content.pack(side="left", fill="both", expand=True)

        self._build_sidebar()

    def _build_sidebar(self):
        f = self.sidebar
        # Logo
        tk.Label(f, text="📘", font=("Segoe UI", 32), bg=COLORS["bg_card"],
                 fg=COLORS["accent"]).pack(pady=(28, 4))
        tk.Label(f, text="Study\nPlanner", font=("Segoe UI", 13, "bold"),
                 bg=COLORS["bg_card"], fg=COLORS["text"],
                 justify="center").pack(pady=(0, 30))

        nav_items = [
            ("🏠  Dashboard",    "dashboard"),
            ("➕  Add Task",      "add_task"),
            ("📋  All Tasks",     "all_tasks"),
            ("⏳  Pending",       "pending"),
            ("✅  Completed",     "completed"),
            ("🔥  High Priority", "high_priority"),
            ("⚠️  Overdue",       "overdue"),
            ("📊  Statistics",   "statistics"),
        ]
        self.nav_buttons = {}
        for label, page in nav_items:
            btn = tk.Button(
                f, text=label, font=FONT_BTN,
                bg=COLORS["bg_card"], fg=COLORS["text_muted"],
                activebackground=COLORS["accent"], activeforeground="white",
                bd=0, pady=10, padx=14, anchor="w",
                cursor="hand2", relief="flat",
                command=lambda p=page: self.show_page(p)
            )
            btn.pack(fill="x", padx=8, pady=2)
            self.nav_buttons[page] = btn

        # Version label at bottom
        tk.Label(f, text="v1.0 — 2026", font=FONT_SMALL,
                 bg=COLORS["bg_card"], fg=COLORS["border"]).pack(side="bottom", pady=12)

    def _highlight_nav(self, active):
        for page, btn in self.nav_buttons.items():
            if page == active:
                btn.config(bg=COLORS["accent"], fg="white")
            else:
                btn.config(bg=COLORS["bg_card"], fg=COLORS["text_muted"])

    def show_page(self, page_name):
        for w in self.content.winfo_children():
            w.destroy()
        self.current_page = page_name
        self._highlight_nav(page_name)
        pages = {
            "dashboard":    self._page_dashboard,
            "add_task":     self._page_add_task,
            "all_tasks":    self._page_all_tasks,
            "pending":      self._page_pending,
            "completed":    self._page_completed,
            "high_priority":self._page_high_priority,
            "overdue":      self._page_overdue,
            "statistics":   self._page_statistics,
        }
        pages[page_name]()

    # ── Reusable widgets ──────────────────────
    def _page_header(self, parent, icon, title, subtitle=""):
        hdr = tk.Frame(parent, bg=COLORS["bg_dark"])
        hdr.pack(fill="x", padx=28, pady=(24, 8))
        tk.Label(hdr, text=f"{icon}  {title}", font=FONT_TITLE,
                 bg=COLORS["bg_dark"], fg=COLORS["text"]).pack(anchor="w")
        if subtitle:
            tk.Label(hdr, text=subtitle, font=FONT_BODY,
                     bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(anchor="w", pady=(2,0))
        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=28, pady=(6, 14))

    def _card(self, parent, **kwargs):
        c = tk.Frame(parent, bg=COLORS["bg_card"],
                     highlightbackground=COLORS["border"], highlightthickness=1,
                     **kwargs)
        return c

    def _label_input_row(self, parent, label_text, widget):
        row = tk.Frame(parent, bg=COLORS["bg_card"])
        row.pack(fill="x", pady=6)
        tk.Label(row, text=label_text, font=FONT_BODY, width=14, anchor="w",
                 bg=COLORS["bg_card"], fg=COLORS["text"]).pack(side="left", padx=(0,8))
        widget_frame = tk.Frame(row, bg=COLORS["bg_card"])
        widget_frame.pack(side="left", fill="x", expand=True)
        widget(widget_frame)

    def _make_treeview(self, parent, columns):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                        background=COLORS["bg_input"],
                        foreground=COLORS["text"],
                        fieldbackground=COLORS["bg_input"],
                        rowheight=32,
                        font=FONT_BODY,
                        borderwidth=0)
        style.configure("Custom.Treeview.Heading",
                        background=COLORS["bg_card"],
                        foreground=COLORS["accent"],
                        font=FONT_H3,
                        relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", COLORS["accent"])],
                  foreground=[("selected", "white")])

        frame = tk.Frame(parent, bg=COLORS["bg_dark"])
        frame.pack(fill="both", expand=True, padx=28, pady=4)

        tree = ttk.Treeview(frame, columns=columns, show="headings",
                            style="Custom.Treeview")

        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True)
        return tree

    def _populate_tree(self, tree, tasks):
        for row in tree.get_children():
            tree.delete(row)
        for t in tasks:
            d = days_until(t["deadline"])
            if t["status"] == "Completed":
                tag = "completed"
            elif is_overdue(t["deadline"]):
                tag = "overdue"
            elif d is not None and d <= 2:
                tag = "urgent"
            else:
                tag = t["priority"].lower()

            deadline_display = t["deadline"]
            if d is not None and t["status"] == "Pending":
                if d < 0:
                    deadline_display += f"  (overdue {abs(d)}d)"
                elif d == 0:
                    deadline_display += "  (today!)"
                elif d <= 3:
                    deadline_display += f"  ({d}d left)"

            tree.insert("", "end",
                        values=(t["subject"], deadline_display,
                                t["priority"], t["status"]),
                        tags=(tag,))

        tree.tag_configure("high",      foreground=COLORS["high"])
        tree.tag_configure("medium",    foreground=COLORS["warning"])
        tree.tag_configure("low",       foreground=COLORS["low"])
        tree.tag_configure("completed", foreground=COLORS["success"])
        tree.tag_configure("overdue",   foreground=COLORS["danger"])
        tree.tag_configure("urgent",    foreground=COLORS["warning"])

    # ── Action helpers ────────────────────────
    def _get_selected_task(self, tree):
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a task first.")
            return None, None
        item = tree.item(sel[0])
        subject = item["values"][0]
        # match by subject+deadline to be safe
        deadline_raw = item["values"][1].split("  ")[0]
        for i, t in enumerate(self.tasks):
            if t["subject"] == subject and t["deadline"] == deadline_raw:
                return i, t
        return None, None

    def _action_bar(self, parent, tree, show_add=True):
        bar = tk.Frame(parent, bg=COLORS["bg_dark"])
        bar.pack(fill="x", padx=28, pady=(0, 10))

        def _btn(text, color, cmd):
            tk.Button(bar, text=text, font=FONT_BTN,
                      bg=color, fg="white", activebackground=color,
                      bd=0, padx=16, pady=7, cursor="hand2",
                      relief="flat", command=cmd).pack(side="left", padx=4)

        if show_add:
            _btn("➕ Add New", COLORS["accent"],  lambda: self.show_page("add_task"))
        _btn("✅ Mark Done",  COLORS["success"],  lambda: self._do_mark(tree))
        _btn("🗑️ Delete",     COLORS["danger"],   lambda: self._do_delete(tree))
        _btn("🔄 Refresh",    COLORS["bg_input"], lambda: self.show_page(self.current_page))

    def _do_mark(self, tree):
        idx, task = self._get_selected_task(tree)
        if task is None:
            return
        if task["status"] == "Completed":
            messagebox.showinfo("Already Done", f'"{task["subject"]}" is already completed.')
            return
        self.tasks[idx]["status"] = "Completed"
        save_tasks(self.tasks)
        messagebox.showinfo("✅ Done!", f'"{task["subject"]}" marked as Completed!')
        self.show_page(self.current_page)

    def _do_delete(self, tree):
        idx, task = self._get_selected_task(tree)
        if task is None:
            return
        if not messagebox.askyesno("Confirm Delete",
                                   f'Delete "{task["subject"]}"?\nThis cannot be undone.'):
            return
        self.tasks.pop(idx)
        save_tasks(self.tasks)
        messagebox.showinfo("Deleted", "Task removed successfully.")
        self.show_page(self.current_page)

    # ═══════════════════════════════════════════
    #  PAGE 1 — DASHBOARD
    # ═══════════════════════════════════════════
    def _page_dashboard(self):
        self._page_header(self.content, "🏠", "Dashboard",
                          f"Welcome back! Today is {datetime.today().strftime('%B %d, %Y')}")
        stats = get_stats(self.tasks)

        # Stat cards row
        cards_row = tk.Frame(self.content, bg=COLORS["bg_dark"])
        cards_row.pack(fill="x", padx=28, pady=(0, 18))

        stat_data = [
            ("📚 Total",     stats["total"],     COLORS["accent"]),
            ("⏳ Pending",   stats["pending"],   COLORS["warning"]),
            ("✅ Completed", stats["completed"], COLORS["success"]),
            ("⚠️ Overdue",   stats["overdue"],   COLORS["danger"]),
            ("🔥 High Pri",  stats["high"],      COLORS["high"]),
        ]
        for label, value, color in stat_data:
            card = tk.Frame(cards_row, bg=COLORS["bg_card"],
                            highlightbackground=color, highlightthickness=2)
            card.pack(side="left", expand=True, fill="both", padx=6, pady=4, ipadx=10, ipady=12)
            tk.Label(card, text=str(value), font=("Segoe UI", 28, "bold"),
                     bg=COLORS["bg_card"], fg=color).pack()
            tk.Label(card, text=label, font=FONT_SMALL,
                     bg=COLORS["bg_card"], fg=COLORS["text_muted"]).pack()

        # Upcoming tasks (next 5 pending sorted)
        tk.Label(self.content, text="📅  Upcoming Tasks (Next 5 Pending)",
                 font=FONT_H2, bg=COLORS["bg_dark"], fg=COLORS["text"]).pack(anchor="w", padx=28)

        pending = [t for t in self.tasks if t["status"] == "Pending"]
        upcoming = sort_tasks(pending)[:5]

        cols = ("Subject", "Deadline", "Priority", "Status")
        tree = self._make_treeview(self.content, cols)
        for col in cols:
            w = 200 if col in ("Subject", "Deadline") else 120
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        self._populate_tree(tree, upcoming)

        if not upcoming:
            tk.Label(self.content, text="🎉  No pending tasks! Great job!",
                     font=FONT_H3, bg=COLORS["bg_dark"], fg=COLORS["success"]).pack(pady=20)

        self._action_bar(self.content, tree)

    # ═══════════════════════════════════════════
    #  PAGE 2 — ADD TASK
    # ═══════════════════════════════════════════
    def _page_add_task(self):
        self._page_header(self.content, "➕", "Add New Task",
                          "Fill in the details below and click Save.")

        outer = tk.Frame(self.content, bg=COLORS["bg_dark"])
        outer.pack(padx=28, pady=4, anchor="nw")

        card = self._card(outer)
        card.pack(ipadx=28, ipady=24, padx=4, pady=4)

        # Subject
        tk.Label(card, text="Subject / Topic", font=FONT_H3,
                 bg=COLORS["bg_card"], fg=COLORS["text"]).grid(row=0, column=0, sticky="w", pady=6, padx=8)
        subject_var = tk.StringVar()
        subject_entry = tk.Entry(card, textvariable=subject_var, font=FONT_BODY,
                                 bg=COLORS["bg_input"], fg=COLORS["text"],
                                 insertbackground=COLORS["text"],
                                 relief="flat", width=38)
        subject_entry.grid(row=0, column=1, padx=14, pady=6, ipady=7)

        # Deadline
        tk.Label(card, text="Deadline (YYYY-MM-DD)", font=FONT_H3,
                 bg=COLORS["bg_card"], fg=COLORS["text"]).grid(row=1, column=0, sticky="w", pady=6, padx=8)
        deadline_var = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))
        deadline_entry = tk.Entry(card, textvariable=deadline_var, font=FONT_BODY,
                                  bg=COLORS["bg_input"], fg=COLORS["text"],
                                  insertbackground=COLORS["text"],
                                  relief="flat", width=38)
        deadline_entry.grid(row=1, column=1, padx=14, pady=6, ipady=7)

        # Priority
        tk.Label(card, text="Priority", font=FONT_H3,
                 bg=COLORS["bg_card"], fg=COLORS["text"]).grid(row=2, column=0, sticky="w", pady=6, padx=8)
        priority_var = tk.StringVar(value="Medium")
        priority_menu = tk.OptionMenu(card, priority_var, "High", "Medium", "Low")
        priority_menu.config(font=FONT_BODY, bg=COLORS["bg_input"], fg=COLORS["text"],
                             activebackground=COLORS["accent"], relief="flat", width=36,
                             highlightthickness=0)
        priority_menu["menu"].config(bg=COLORS["bg_input"], fg=COLORS["text"], font=FONT_BODY)
        priority_menu.grid(row=2, column=1, padx=14, pady=6, sticky="w")

        # Notes (optional)
        tk.Label(card, text="Notes (optional)", font=FONT_H3,
                 bg=COLORS["bg_card"], fg=COLORS["text"]).grid(row=3, column=0, sticky="nw", pady=6, padx=8)
        notes_text = tk.Text(card, font=FONT_BODY, bg=COLORS["bg_input"], fg=COLORS["text"],
                             insertbackground=COLORS["text"], relief="flat",
                             width=38, height=4)
        notes_text.grid(row=3, column=1, padx=14, pady=6)

        # Status info
        status_lbl = tk.Label(card, text="", font=FONT_BODY,
                              bg=COLORS["bg_card"], fg=COLORS["success"])
        status_lbl.grid(row=5, column=0, columnspan=2, pady=4)

        def save():
            subject  = subject_var.get().strip()
            deadline = deadline_var.get().strip()
            priority = priority_var.get()
            notes    = notes_text.get("1.0", "end").strip()

            if not subject:
                messagebox.showerror("Missing Field", "Subject cannot be empty.")
                return
            if not validate_date(deadline):
                messagebox.showerror("Invalid Date",
                                     "Please use YYYY-MM-DD format.\nExample: 2026-03-15")
                return

            task = {
                "subject":  subject,
                "deadline": deadline,
                "priority": priority,
                "status":   "Pending",
                "notes":    notes,
                "created":  datetime.today().strftime("%Y-%m-%d")
            }
            self.tasks.append(task)
            save_tasks(self.tasks)
            status_lbl.config(text=f'✅ Task "{subject}" added successfully!')
            subject_var.set("")
            notes_text.delete("1.0", "end")
            deadline_var.set(datetime.today().strftime("%Y-%m-%d"))
            priority_var.set("Medium")

        def reset():
            subject_var.set("")
            deadline_var.set(datetime.today().strftime("%Y-%m-%d"))
            priority_var.set("Medium")
            notes_text.delete("1.0", "end")
            status_lbl.config(text="")

        btn_frame = tk.Frame(card, bg=COLORS["bg_card"])
        btn_frame.grid(row=4, column=0, columnspan=2, pady=14)
        tk.Button(btn_frame, text="💾  Save Task", font=FONT_BTN,
                  bg=COLORS["accent"], fg="white", activebackground=COLORS["accent"],
                  bd=0, padx=22, pady=9, cursor="hand2", relief="flat",
                  command=save).pack(side="left", padx=8)
        tk.Button(btn_frame, text="🔄  Reset", font=FONT_BTN,
                  bg=COLORS["bg_input"], fg=COLORS["text"], activebackground=COLORS["border"],
                  bd=0, padx=22, pady=9, cursor="hand2", relief="flat",
                  command=reset).pack(side="left", padx=8)
        tk.Button(btn_frame, text="📋  View All Tasks", font=FONT_BTN,
                  bg=COLORS["accent2"], fg=COLORS["bg_dark"], activebackground=COLORS["accent2"],
                  bd=0, padx=22, pady=9, cursor="hand2", relief="flat",
                  command=lambda: self.show_page("all_tasks")).pack(side="left", padx=8)

    # ═══════════════════════════════════════════
    #  PAGE 3 — ALL TASKS
    # ═══════════════════════════════════════════
    def _page_all_tasks(self):
        self._page_header(self.content, "📋", "All Tasks",
                          f"Total: {len(self.tasks)} tasks")

        # Search bar
        search_frame = tk.Frame(self.content, bg=COLORS["bg_dark"])
        search_frame.pack(fill="x", padx=28, pady=(0, 8))
        tk.Label(search_frame, text="🔍 Search:", font=FONT_BODY,
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left")
        search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=search_var, font=FONT_BODY,
                                bg=COLORS["bg_input"], fg=COLORS["text"],
                                insertbackground=COLORS["text"], relief="flat", width=30)
        search_entry.pack(side="left", padx=8, ipady=5)

        cols = ("Subject", "Deadline", "Priority", "Status")
        tree = self._make_treeview(self.content, cols)
        for col, w in zip(cols, (260, 200, 100, 110)):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")

        def refresh_tree(*_):
            q = search_var.get().lower()
            filtered = [t for t in sort_tasks(self.tasks)
                        if q in t["subject"].lower() or q in t["priority"].lower() or q in t["status"].lower()]
            self._populate_tree(tree, filtered)

        search_var.trace_add("write", refresh_tree)
        refresh_tree()

        self._action_bar(self.content, tree)

    # ═══════════════════════════════════════════
    #  PAGE 4 — PENDING
    # ═══════════════════════════════════════════
    def _page_pending(self):
        pending = [t for t in self.tasks if t["status"] == "Pending"]
        self._page_header(self.content, "⏳", "Pending Tasks",
                          f"{len(pending)} task(s) waiting for completion")

        cols = ("Subject", "Deadline", "Priority", "Status")
        tree = self._make_treeview(self.content, cols)
        for col, w in zip(cols, (260, 200, 100, 110)):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        self._populate_tree(tree, sort_tasks(pending))
        self._action_bar(self.content, tree)

    # ═══════════════════════════════════════════
    #  PAGE 5 — COMPLETED
    # ═══════════════════════════════════════════
    def _page_completed(self):
        done = [t for t in self.tasks if t["status"] == "Completed"]
        self._page_header(self.content, "✅", "Completed Tasks",
                          f"🎉 {len(done)} task(s) finished!")

        cols = ("Subject", "Deadline", "Priority", "Status")
        tree = self._make_treeview(self.content, cols)
        for col, w in zip(cols, (260, 200, 100, 110)):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        self._populate_tree(tree, sort_tasks(done))

        bar = tk.Frame(self.content, bg=COLORS["bg_dark"])
        bar.pack(fill="x", padx=28, pady=(0, 10))

        def clear_all():
            if not done:
                return
            if messagebox.askyesno("Clear Completed",
                                   "Remove all completed tasks from the list?"):
                self.tasks = [t for t in self.tasks if t["status"] != "Completed"]
                save_tasks(self.tasks)
                self.show_page("completed")

        tk.Button(bar, text="🗑️ Clear All Completed", font=FONT_BTN,
                  bg=COLORS["danger"], fg="white", activebackground=COLORS["danger"],
                  bd=0, padx=16, pady=7, cursor="hand2", relief="flat",
                  command=clear_all).pack(side="left", padx=4)
        tk.Button(bar, text="🗑️ Delete Selected", font=FONT_BTN,
                  bg=COLORS["bg_input"], fg=COLORS["text"], activebackground=COLORS["border"],
                  bd=0, padx=16, pady=7, cursor="hand2", relief="flat",
                  command=lambda: self._do_delete(tree)).pack(side="left", padx=4)

    # ═══════════════════════════════════════════
    #  PAGE 6 — HIGH PRIORITY
    # ═══════════════════════════════════════════
    def _page_high_priority(self):
        high = [t for t in self.tasks if t["priority"] == "High"]
        self._page_header(self.content, "🔥", "High Priority Tasks",
                          f"{len(high)} high-priority task(s)")

        cols = ("Subject", "Deadline", "Priority", "Status")
        tree = self._make_treeview(self.content, cols)
        for col, w in zip(cols, (260, 200, 100, 110)):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        self._populate_tree(tree, sort_tasks(high))
        self._action_bar(self.content, tree)

    # ═══════════════════════════════════════════
    #  PAGE 7 — OVERDUE
    # ═══════════════════════════════════════════
    def _page_overdue(self):
        overdue = [t for t in self.tasks
                   if t["status"] == "Pending" and is_overdue(t["deadline"])]
        self._page_header(self.content, "⚠️", "Overdue Tasks",
                          f"{len(overdue)} task(s) past deadline — act now!")

        if overdue:
            warning_card = tk.Frame(self.content, bg="#3d1a1a",
                                    highlightbackground=COLORS["danger"], highlightthickness=2)
            warning_card.pack(fill="x", padx=28, pady=(0, 10), ipadx=12, ipady=10)
            tk.Label(warning_card, text="🚨  These tasks have passed their deadline. "
                     "Complete or reschedule them immediately.",
                     font=FONT_BODY, bg="#3d1a1a", fg=COLORS["danger"],
                     wraplength=780, justify="left").pack(anchor="w", padx=8)

        cols = ("Subject", "Deadline", "Priority", "Status")
        tree = self._make_treeview(self.content, cols)
        for col, w in zip(cols, (260, 200, 100, 110)):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")
        self._populate_tree(tree, sort_tasks(overdue))
        self._action_bar(self.content, tree)

    # ═══════════════════════════════════════════
    #  PAGE 8 — STATISTICS
    # ═══════════════════════════════════════════
    def _page_statistics(self):
        self._page_header(self.content, "📊", "Statistics & Analytics",
                          "Visual overview of your study progress")
        stats = get_stats(self.tasks)

        outer = tk.Frame(self.content, bg=COLORS["bg_dark"])
        outer.pack(fill="both", expand=True, padx=28, pady=4)

        # ── Row 1: Summary cards ──────────────
        row1 = tk.Frame(outer, bg=COLORS["bg_dark"])
        row1.pack(fill="x", pady=(0, 16))

        def stat_card(parent, title, value, color, detail=""):
            c = tk.Frame(parent, bg=COLORS["bg_card"],
                         highlightbackground=color, highlightthickness=2)
            c.pack(side="left", expand=True, fill="both", padx=6, ipadx=10, ipady=16)
            tk.Label(c, text=title, font=FONT_SMALL, bg=COLORS["bg_card"],
                     fg=COLORS["text_muted"]).pack()
            tk.Label(c, text=str(value), font=("Segoe UI", 30, "bold"),
                     bg=COLORS["bg_card"], fg=color).pack()
            if detail:
                tk.Label(c, text=detail, font=FONT_SMALL,
                         bg=COLORS["bg_card"], fg=COLORS["text_muted"]).pack()

        if stats["total"] > 0:
            pct = round(stats["completed"] / stats["total"] * 100)
        else:
            pct = 0

        stat_card(row1, "Total Tasks",     stats["total"],     COLORS["accent"])
        stat_card(row1, "Completed",       stats["completed"], COLORS["success"],
                  f"{pct}% done")
        stat_card(row1, "Pending",         stats["pending"],   COLORS["warning"])
        stat_card(row1, "Overdue",         stats["overdue"],   COLORS["danger"],
                  "Act now!")
        stat_card(row1, "High Priority",   stats["high"],      COLORS["high"],
                  "pending only")

        # ── Row 2: Canvas bar charts ──────────
        row2 = tk.Frame(outer, bg=COLORS["bg_dark"])
        row2.pack(fill="x", pady=(0, 16))

        def draw_bar_chart(parent, title, data_dict, colors_dict):
            card = self._card(parent)
            card.pack(side="left", expand=True, fill="both", padx=6, ipady=8)
            tk.Label(card, text=title, font=FONT_H3,
                     bg=COLORS["bg_card"], fg=COLORS["text"]).pack(pady=(8, 4))
            canvas = tk.Canvas(card, bg=COLORS["bg_card"],
                               highlightthickness=0, height=140, width=260)
            canvas.pack(padx=12, pady=4)

            total = sum(data_dict.values()) or 1
            max_val = max(data_dict.values(), default=1) or 1
            bar_w = 46
            gap   = 18
            base_y = 120
            bar_area = 90
            x = 24

            for label, val in data_dict.items():
                bar_h = int(val / max_val * bar_area) if max_val else 0
                color = colors_dict.get(label, COLORS["accent"])
                canvas.create_rectangle(x, base_y - bar_h, x + bar_w, base_y,
                                        fill=color, outline="")
                canvas.create_text(x + bar_w // 2, base_y - bar_h - 10,
                                   text=str(val), fill=COLORS["text"],
                                   font=("Segoe UI", 9, "bold"))
                canvas.create_text(x + bar_w // 2, base_y + 12,
                                   text=label, fill=COLORS["text_muted"],
                                   font=("Segoe UI", 8))
                x += bar_w + gap

        priority_counts = {
            "High":   sum(1 for t in self.tasks if t["priority"] == "High"),
            "Medium": sum(1 for t in self.tasks if t["priority"] == "Medium"),
            "Low":    sum(1 for t in self.tasks if t["priority"] == "Low"),
        }
        status_counts = {
            "Pending":   stats["pending"],
            "Completed": stats["completed"],
            "Overdue":   stats["overdue"],
        }

        draw_bar_chart(row2, "📌 Tasks by Priority", priority_counts,
                       {"High": COLORS["high"], "Medium": COLORS["warning"], "Low": COLORS["low"]})
        draw_bar_chart(row2, "📊 Tasks by Status", status_counts,
                       {"Pending": COLORS["warning"], "Completed": COLORS["success"],
                        "Overdue": COLORS["danger"]})

        # ── Progress bar ──────────────────────
        prog_card = self._card(outer)
        prog_card.pack(fill="x", padx=6, pady=4, ipadx=16, ipady=12)
        tk.Label(prog_card, text=f"🎯  Overall Completion Progress — {pct}%",
                 font=FONT_H3, bg=COLORS["bg_card"], fg=COLORS["text"]).pack(anchor="w", padx=8, pady=(6, 2))

        canvas_p = tk.Canvas(prog_card, bg=COLORS["bg_card"],
                             highlightthickness=0, height=30)
        canvas_p.pack(fill="x", padx=8, pady=(0, 8))

        def draw_progress(_event=None):
            canvas_p.delete("all")
            w = canvas_p.winfo_width() or 700
            h = 22
            r = 11
            # background
            canvas_p.create_rounded_rect = None
            canvas_p.create_rectangle(0, 4, w, h + 4, fill=COLORS["bg_input"], outline="")
            # fill
            fill_w = int(w * pct / 100)
            if fill_w > 0:
                canvas_p.create_rectangle(0, 4, fill_w, h + 4,
                                          fill=COLORS["accent"], outline="")
            canvas_p.create_text(w // 2, h // 2 + 4, text=f"{pct}%",
                                  fill="white", font=("Segoe UI", 9, "bold"))

        canvas_p.bind("<Configure>", draw_progress)
        self.after(50, draw_progress)

        # ── Recent activity ───────────────────
        if self.tasks:
            tk.Label(outer, text="🕐  Recently Added Tasks (last 3)",
                     font=FONT_H3, bg=COLORS["bg_dark"], fg=COLORS["text"]).pack(anchor="w", pady=(8, 4))
            recent = sorted(self.tasks,
                            key=lambda t: t.get("created", "0000-00-00"),
                            reverse=True)[:3]
            for t in recent:
                row = tk.Frame(outer, bg=COLORS["bg_card"])
                row.pack(fill="x", pady=2, padx=6, ipadx=10, ipady=6)
                color = COLORS[t["priority"].lower()]
                tk.Label(row, text="●", font=FONT_BODY,
                         bg=COLORS["bg_card"], fg=color).pack(side="left", padx=6)
                tk.Label(row, text=t["subject"], font=FONT_BODY,
                         bg=COLORS["bg_card"], fg=COLORS["text"]).pack(side="left")
                tk.Label(row, text=f"  {t['deadline']}  |  {t['priority']}  |  {t['status']}",
                         font=FONT_SMALL, bg=COLORS["bg_card"],
                         fg=COLORS["text_muted"]).pack(side="left")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = StudyPlannerApp()
    app.mainloop()
