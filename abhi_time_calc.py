import tkinter as tk
from tkinter import messagebox

# Conversion rule:
# 1 Bigha = 20 Biswa
BISWA_IN_BIGHA = 60

# Default rows shown on startup / after clear
DEFAULT_ROWS = 6


class RakbaCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Abhi's Time Calculator HH:MM")
        self.root.geometry("500x500")
        self.root.resizable(False, False)

        # Store all (bigha_entry, biswa_entry) row pairs
        self.entries = []

        # Validation (allow only digits)
        self.vcmd = (
            self.root.register(self.validate_number),
            "%P"
        )

        # ==============================
        # TOP INPUT AREA
        # ==============================
        top_frame = tk.Frame(root)
        top_frame.pack(pady=10)

        tk.Label(
            top_frame,
            text="Enter number of rows:"
        ).grid(row=0, column=0, padx=5)

        self.row_input = tk.Entry(top_frame, width=10)
        self.row_input.grid(row=0, column=1, padx=5)

        # Press Enter in row input -> create rows
        self.row_input.bind(
            "<Return>",
            lambda e: self.create_rows_from_input()
        )

        tk.Button(
            top_frame,
            text="Create Rows",
            command=self.create_rows_from_input
        ).grid(row=0, column=2, padx=5)

        # ==============================
        # SCROLLABLE AREA
        # ==============================
        container = tk.Frame(root)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, height=250)
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        # Inner frame placed inside canvas
        self.entry_frame = tk.Frame(
            self.canvas,
            padx=30
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.entry_frame,
            anchor="nw"
        )

        # Update scroll region whenever frame size changes
        self.entry_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        # Center the frame whenever canvas resizes
        self.canvas.bind(
            "<Configure>",
            self.center_frame
        )

        # Mouse wheel scrolling
        self.canvas.bind_all(
            "<MouseWheel>",
            self._on_mousewheel
        )

        # ==============================
        # HEADERS
        # ==============================
        tk.Label(
            self.entry_frame,
            text="HOURS",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, padx=10)

        tk.Label(
            self.entry_frame,
            text="MINUTES",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=1, padx=10)

        # Add default rows
        self.create_default_rows()

        # ==============================
        # BUTTONS
        # ==============================
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Add Row",
            width=10,
            command=self.add_row
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            button_frame,
            text="Add",
            width=10,
            command=self.add_all
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            button_frame,
            text="Sub",
            width=10,
            command=self.subtract_all
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            button_frame,
            text="Clear",
            width=10,
            command=self.clear
        ).grid(row=0, column=3, padx=5)

        # ==============================
        # RESULT LABEL
        # ==============================
        self.result_var = tk.StringVar()

        tk.Label(
            root,
            textvariable=self.result_var,
            font=("Arial", 14, "bold"),
            fg="blue"
        ).pack(pady=10)

        # ==============================
        # GLOBAL SHORTCUTS
        # ==============================
        self.root.bind_all(
            "<Key-plus>",
            self.handle_add_shortcut
        )
        self.root.bind_all(
            "<Key-KP_Add>",
            self.handle_add_shortcut
        )

        self.root.bind_all(
            "<Key-minus>",
            self.handle_subtract_shortcut
        )
        self.root.bind_all(
            "<Key-KP_Subtract>",
            self.handle_subtract_shortcut
        )

        # Focus first field
        if self.entries:
            self.entries[0][0].focus_set()

    # ==============================
    # VALIDATE INPUT
    # Only numbers allowed
    # ==============================
    def validate_number(self, value):
        return value.isdigit() or value == ""

    # ==============================
    # SHORTCUT HANDLERS
    # Prevent + / - insertion
    # ==============================
    def handle_add_shortcut(self, event=None):
        self.add_all()
        return "break"

    def handle_subtract_shortcut(self, event=None):
        self.subtract_all()
        return "break"

    # ==============================
    # CREATE DEFAULT ROWS
    # ==============================
    def create_default_rows(self):
        for _ in range(DEFAULT_ROWS):
            self.add_row()

    # ==============================
    # CENTER INNER FRAME
    # ==============================
    def center_frame(self, event=None):
        canvas_width = self.canvas.winfo_width()
        frame_width = self.entry_frame.winfo_reqwidth()

        x = (canvas_width - frame_width) // 2
        if x < 0:
            x = 0

        self.canvas.coords(
            self.canvas_window,
            x,
            0
        )

    # ==============================
    # MOUSE WHEEL SCROLL
    # ==============================
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    # ==============================
    # CREATE ROWS FROM INPUT
    # Exact total rows
    # ==============================
    def create_rows_from_input(self):
        try:
            count = self.row_input.get()

            if count == "":
                return

            count = int(count)

            if count <= 0:
                messagebox.showerror(
                    "Error",
                    "Enter positive number"
                )
                return

            # Remove all rows
            self.destroy_all_rows()

            # Create exact rows
            for _ in range(count):
                self.add_row()

            self.entries[0][0].focus_set()

        except ValueError:
            messagebox.showerror(
                "Error",
                "Invalid input"
            )

    # ==============================
    # ADD ONE ROW
    # ==============================
    def add_row(self):
        row_number = len(self.entries) + 1

        bigha_entry = tk.Entry(
            self.entry_frame,
            width=10,
            validate="key",
            validatecommand=self.vcmd
        )
        bigha_entry.grid(
            row=row_number,
            column=0,
            padx=5,
            pady=3
        )

        biswa_entry = tk.Entry(
            self.entry_frame,
            width=10,
            validate="key",
            validatecommand=self.vcmd
        )
        biswa_entry.grid(
            row=row_number,
            column=1,
            padx=5,
            pady=3
        )

        self.entries.append(
            (bigha_entry, biswa_entry)
        )

    # ==============================
    # DESTROY ALL ROWS
    # ==============================
    def destroy_all_rows(self):
        for bigha_entry, biswa_entry in self.entries:
            bigha_entry.destroy()
            biswa_entry.destroy()

        self.entries.clear()

    # ==============================
    # ADD CALCULATION
    # ==============================
    def add_all(self):
        total_biswa = 0

        try:
            for bigha_entry, biswa_entry in self.entries:
                bigha = int(
                    bigha_entry.get() or 0
                )
                biswa = int(
                    biswa_entry.get() or 0
                )

                total_biswa += (
                    bigha * BISWA_IN_BIGHA + biswa
                )

            final_bigha = (
                total_biswa // BISWA_IN_BIGHA
            )
            final_biswa = (
                total_biswa % BISWA_IN_BIGHA
            )

            self.result_var.set(
                f"Total: {final_bigha} "
                f"Hours {final_biswa} Minutes"
            )

        except ValueError:
            messagebox.showerror(
                "Error",
                "Invalid input"
            )

    # ==============================
    # SUBTRACT CALCULATION
    # ==============================
    def subtract_all(self):
        try:
            if not self.entries:
                return

            first_bigha = int(
                self.entries[0][0].get() or 0
            )
            first_biswa = int(
                self.entries[0][1].get() or 0
            )

            total_biswa = (
                first_bigha * BISWA_IN_BIGHA
                + first_biswa
            )

            for (
                bigha_entry,
                biswa_entry
            ) in self.entries[1:]:

                bigha = int(
                    bigha_entry.get() or 0
                )
                biswa = int(
                    biswa_entry.get() or 0
                )

                total_biswa -= (
                    bigha * BISWA_IN_BIGHA
                    + biswa
                )

            final_bigha = (
                total_biswa // BISWA_IN_BIGHA
            )
            final_biswa = (
                total_biswa % BISWA_IN_BIGHA
            )

            self.result_var.set(
                f"Result: {final_bigha} "
                f"Hours {final_biswa} Minutes"
            )

        except ValueError:
            messagebox.showerror(
                "Error",
                "Invalid input"
            )

    # ==============================
    # CLEAR
    # Reset to default 6 rows
    # ==============================
    def clear(self):
        self.destroy_all_rows()
        self.result_var.set("")
        self.create_default_rows()

        if self.entries:
            self.entries[0][0].focus_set()


# ==============================
# MAIN
# ==============================
root = tk.Tk()
app = RakbaCalculator(root)
root.mainloop()