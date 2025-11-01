import tkinter as tk
from tkinter import ttk, messagebox


class DeadlockDetection:
    def __init__(self, master):
        self.master = master
        self.master.title("Deadlock Detection and Prevention")
        self.master.geometry("1400x900")
        self.master.minsize(800, 600)
        
        # Modern color scheme
        self.bg_color = "#f5f7fa"
        self.card_bg = "#ffffff"
        self.primary_color = "#6366f1"
        self.primary_hover = "#4f46e5"
        self.text_color = "#1e293b"
        self.text_secondary = "#64748b"
        
        self.master.configure(bg=self.bg_color)
        
        # Configure styles
        self.setup_styles()
        
        # Main container with responsive grid
        self.container = tk.Frame(master, bg=self.bg_color)
        self.container.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Configure container to be responsive
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Card frame for content
        self.card_frame = tk.Frame(self.container, bg=self.card_bg, relief=tk.FLAT, bd=0)
        self.card_frame.grid(row=0, column=0, sticky="nsew")
        
        # Add subtle shadow effect
        self.shadow_frame = tk.Frame(self.container, bg="#e2e8f0", relief=tk.FLAT)
        self.shadow_frame.place(in_=self.card_frame, x=4, y=4, relwidth=1, relheight=1)
        self.card_frame.lift()
        
        # Content frame inside card
        self.main_frame = tk.Frame(self.card_frame, bg=self.card_bg)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=60, pady=50)
        
        # Configure main_frame for responsive layout
        for i in range(10):
            self.main_frame.grid_rowconfigure(i, weight=0)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(1, weight=2)
        
        self.show_initial_screen()
        
        self.allocation_matrix = []
        self.request_matrix = []
        self.available_vector = []

    def setup_styles(self):
        style = ttk.Style()
        
        # Entry style
        style.configure("Modern.TEntry",
                       fieldbackground="white",
                       borderwidth=2,
                       relief="solid",
                       padding=12,
                       font=("Segoe UI", 11))
        
        # Label style
        style.configure("Modern.TLabel",
                       background=self.card_bg,
                       foreground=self.text_color,
                       font=("Segoe UI", 11))
        
        style.configure("Title.TLabel",
                       background=self.card_bg,
                       foreground=self.text_color,
                       font=("Segoe UI", 28, "bold"))
        
        style.configure("Subtitle.TLabel",
                       background=self.card_bg,
                       foreground=self.text_secondary,
                       font=("Segoe UI", 12))
        
        style.configure("Heading.TLabel",
                       background=self.card_bg,
                       foreground=self.text_color,
                       font=("Segoe UI", 16, "bold"))

    def create_modern_button(self, parent, text, command, row, column, columnspan=1):
        # Button container for hover effect
        btn_frame = tk.Frame(parent, bg=self.card_bg)
        btn_frame.grid(row=row, column=column, columnspan=columnspan, pady=20, sticky="ew")
        
        button = tk.Button(btn_frame,
                          text=text,
                          command=command,
                          bg=self.primary_color,
                          fg="white",
                          font=("Segoe UI", 12, "bold"),
                          relief=tk.FLAT,
                          cursor="hand2",
                          padx=40,
                          pady=15,
                          activebackground=self.primary_hover,
                          activeforeground="white",
                          bd=0)
        button.pack(pady=5)
        
        # Hover effects
        button.bind("<Enter>", lambda e: button.config(bg=self.primary_hover))
        button.bind("<Leave>", lambda e: button.config(bg=self.primary_color))
        
        return button

    def create_modern_entry(self, parent, row, column, width=20, sticky="ew"):
        entry_frame = tk.Frame(parent, bg=self.card_bg)
        entry_frame.grid(row=row, column=column, padx=15, pady=10, sticky=sticky)
        
        entry = tk.Entry(entry_frame,
                        font=("Segoe UI", 11),
                        bg="white",
                        fg=self.text_color,
                        relief=tk.SOLID,
                        bd=1,
                        width=width,
                        insertbackground=self.primary_color)
        entry.pack(padx=2, pady=2, ipady=8, ipadx=10)
        
        # Focus effects
        def on_focus_in(e):
            entry.config(relief=tk.SOLID, bd=2)
        
        def on_focus_out(e):
            entry.config(relief=tk.SOLID, bd=1)
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        
        return entry

    def show_initial_screen(self):
        # Title section
        title = ttk.Label(self.main_frame,
                         text="Deadlock Detection & Prevention",
                         style="Title.TLabel")
        title.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        subtitle = ttk.Label(self.main_frame,
                            text="Configure system parameters to analyze deadlock scenarios",
                            style="Subtitle.TLabel")
        subtitle.grid(row=1, column=0, columnspan=2, pady=(0, 40))
        
        # Separator
        separator = tk.Frame(self.main_frame, height=2, bg="#e2e8f0")
        separator.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 30))
        
        # Input section
        input_section = tk.Frame(self.main_frame, bg=self.card_bg)
        input_section.grid(row=3, column=0, columnspan=2, pady=20)
        input_section.grid_columnconfigure(0, weight=1)
        input_section.grid_columnconfigure(1, weight=2)
        
        # Processes
        processes_label = ttk.Label(input_section,
                                   text="Number of Processes:",
                                   style="Modern.TLabel")
        processes_label.grid(row=0, column=0, sticky=tk.E, padx=20, pady=15)
        
        self.processes_entry = self.create_modern_entry(input_section, 0, 1, width=15)
        
        # Resources
        resources_label = ttk.Label(input_section,
                                   text="Number of Resources:",
                                   style="Modern.TLabel")
        resources_label.grid(row=1, column=0, sticky=tk.E, padx=20, pady=15)
        
        self.resources_entry = self.create_modern_entry(input_section, 1, 1, width=15)
        
        # Next button
        self.create_modern_button(self.main_frame, "Continue →", self.next_step, 4, 0, 2)

    def next_step(self):
        try:
            self.num_processes = int(self.processes_entry.get())
            self.num_resources = int(self.resources_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Input", 
                               "Please enter valid integers for processes and resources.")
            return
        
        self.input_allocation_request()

    def input_allocation_request(self):
        self.clear_window()
        
        # Scrollable canvas for matrix inputs
        canvas = tk.Canvas(self.main_frame, bg=self.card_bg, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.card_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Allocation Matrix Section
        alloc_heading = ttk.Label(scrollable_frame,
                                 text="Allocation Matrix",
                                 style="Heading.TLabel")
        alloc_heading.grid(row=0, column=0, columnspan=max(self.num_resources, 2),
                          pady=(0, 20), sticky="w")
        
        self.allocation_matrix = self.create_matrix_input(scrollable_frame,
                                                         self.num_processes,
                                                         self.num_resources, 1)
        
        # Separator
        sep1 = tk.Frame(scrollable_frame, height=2, bg="#e2e8f0")
        sep1.grid(row=self.num_processes + 1, column=0,
                 columnspan=max(self.num_resources, 2),
                 sticky="ew", pady=30)
        
        # Request Matrix Section
        req_heading = ttk.Label(scrollable_frame,
                               text="Request Matrix",
                               style="Heading.TLabel")
        req_heading.grid(row=self.num_processes + 2, column=0,
                        columnspan=max(self.num_resources, 2),
                        pady=(0, 20), sticky="w")
        
        self.request_matrix = self.create_matrix_input(scrollable_frame,
                                                      self.num_processes,
                                                      self.num_resources,
                                                      self.num_processes + 3)
        
        # Separator
        sep2 = tk.Frame(scrollable_frame, height=2, bg="#e2e8f0")
        sep2.grid(row=(self.num_processes * 2) + 3, column=0,
                 columnspan=max(self.num_resources, 2),
                 sticky="ew", pady=30)
        
        # Available Vector Section
        avail_heading = ttk.Label(scrollable_frame,
                                 text="Available Resources Vector",
                                 style="Heading.TLabel")
        avail_heading.grid(row=(self.num_processes * 2) + 4, column=0,
                          columnspan=max(self.num_resources, 2),
                          pady=(0, 20), sticky="w")
        
        self.available_vector = self.create_vector_input(scrollable_frame,
                                                        self.num_resources,
                                                        (self.num_processes * 2) + 5)
        
        # Detect button
        btn_row = (self.num_processes * 2) + 6
        self.create_modern_button(scrollable_frame, "Detect Deadlock", 
                                 self.detect_deadlock, btn_row, 0,
                                 max(self.num_resources, 2))
        
        canvas.grid(row=0, column=0, sticky="nsew", padx=20)
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

    def create_matrix_input(self, parent, rows, cols, start_row):
        matrix = []
        for i in range(rows):
            row_entries = []
            row_label = ttk.Label(parent, text=f"P{i}:",
                                 style="Modern.TLabel",
                                 font=("Segoe UI", 10, "bold"))
            row_label.grid(row=start_row + i, column=0, padx=(0, 10), pady=5, sticky="e")
            
            for j in range(cols):
                entry = tk.Entry(parent,
                               font=("Segoe UI", 11),
                               bg="white",
                               fg=self.text_color,
                               relief=tk.SOLID,
                               bd=1,
                               width=8,
                               justify="center")
                entry.grid(row=start_row + i, column=j + 1, padx=5, pady=5)
                entry.insert(0, "0")
                row_entries.append(entry)
            matrix.append(row_entries)
        return matrix
    
    def create_vector_input(self, parent, size, start_row):
        vector = []
        for i in range(size):
            col_label = ttk.Label(parent, text=f"R{i}:",
                                 style="Modern.TLabel",
                                 font=("Segoe UI", 10))
            col_label.grid(row=start_row, column=i * 2, padx=(10, 5), pady=5)
            
            entry = tk.Entry(parent,
                           font=("Segoe UI", 11),
                           bg="white",
                           fg=self.text_color,
                           relief=tk.SOLID,
                           bd=1,
                           width=8,
                           justify="center")
            entry.grid(row=start_row, column=i * 2 + 1, padx=(0, 10), pady=5)
            entry.insert(0, "0")
            vector.append(entry)
        return vector

    def get_matrix(self, matrix):
        result = []
        for row in matrix:
            result.append([int(entry.get()) for entry in row])
        return result

    def get_vector(self, vector):
        return [int(entry.get()) for entry in vector]

    def detect_deadlock(self):
        try:
            allocation = self.get_matrix(self.allocation_matrix)
            request = self.get_matrix(self.request_matrix)
            available = self.get_vector(self.available_vector)
        except ValueError:
            messagebox.showerror("Invalid Input",
                               "Please enter valid integers for matrix values.")
            return
        
        work = available[:]
        finish = [False] * self.num_processes
        safe_sequence = []

        for _ in range(self.num_processes):
            process_found = False
            for i in range(self.num_processes):
                if not finish[i]:
                    if all(request[i][j] <= work[j] for j in range(self.num_resources)):
                        work = [work[j] + allocation[i][j] for j in range(self.num_resources)]
                        finish[i] = True
                        safe_sequence.append(f"P{i}")
                        process_found = True
                        break

            if not process_found:
                break

        if all(finish):
            sequence_str = " → ".join(safe_sequence)
            messagebox.showinfo("✓ System Safe",
                              f"No Deadlock Detected!\n\nSafe Sequence:\n{sequence_str}")
        else:
            deadlocked = [f"P{i}" for i, finished in enumerate(finish) if not finished]
            messagebox.showerror("✗ Deadlock Detected",
                               f"System is in Deadlock!\n\nDeadlocked Processes:\n{', '.join(deadlocked)}")

    def clear_window(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()


def main():
    root = tk.Tk()
    app = DeadlockDetection(root)
    root.mainloop()


if __name__ == "__main__":
    main()
