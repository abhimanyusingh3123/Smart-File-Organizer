
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import csv
from tkinter import filedialog

from organizer import organize_files, undo_organization, find_duplicate_files


class FileOrganizerGUI:

    def __init__(self, root):

        self.root = root
        self.root.title("Smart File Organizer")
        self.root.geometry("700x600")
        self.root.minsize(600, 500)

        self.selected_folder = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):

        # Main heading
        title = tk.Label(
            self.root,
            text="SMART FILE ORGANIZER",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=20)

        subtitle = tk.Label(
            self.root,
            text="Organize your files automatically",
            font=("Arial", 11)
        )
        subtitle.pack(pady=5)

        # Folder selection frame
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(fill="x", padx=25, pady=20)

        folder_entry = tk.Entry(
            folder_frame,
            textvariable=self.selected_folder,
            font=("Arial", 10),
            width=55
        )
        folder_entry.pack(side="left", padx=5, ipady=5)

        browse_button = tk.Button(
            folder_frame,
            text="Browse",
            command=self.browse_folder,
            width=12
        )
        browse_button.pack(side="left", padx=5)

        # Organize button
        organize_button = tk.Button(
            self.root,
            text="ORGANIZE FILES",
            command=self.start_organizing,
            bg="#2E8B57",
            fg="white",
            font=("Arial", 12, "bold"),
            width=25,
            height=2
        )
        organize_button.pack(pady=10)

        # Undo button
        undo_button = tk.Button(
            self.root,
            text="UNDO",
            command=self.undo_files,
            bg="#C0392B",
            fg="white",
            font=("Arial", 12, "bold"),
            width=25,
            height=2
        )
        undo_button.pack(pady=10)
        duplicate_button = tk.Button(
            self.root,
            text="SCAN DUPLICATE FILES",
            command=self.scan_duplicates,
            bg="#2874A6",
            fg="white",
            font=("Arial", 12, "bold"),
            width=25,
            height=2
        )
        duplicate_button.pack(pady=10)
                # Search File Section
        search_label = tk.Label(
            self.root,
            text="SEARCH FILE",
            font=("Arial", 12, "bold")
        )
        search_label.pack(pady=10)

        self.search_entry = tk.Entry(
            self.root,
            font=("Arial", 11),
            width=35
        )
        self.search_entry.pack(pady=5)

        search_button = tk.Button(
            self.root,
            text="SEARCH",
            command=self.search_file,
            bg="#2874A6",
            fg="white",
            font=("Arial", 11, "bold"),
            width=20
        )
        search_button.pack(pady=5)

        # Progress bar
        self.progress = ttk.Progressbar(
            self.root,
            mode="indeterminate",
            length=450
        )
        self.progress.pack(pady=15)

        # Result label
        self.result_label = tk.Label(
            self.root,
            text="Ready to organize files",
            font=("Arial", 11, "bold")
        )
        self.result_label.pack(pady=10)

        # Activity log heading
        log_heading = tk.Label(
            self.root,
            text="ACTIVITY LOG",
            font=("Arial", 12, "bold")
        )
        log_heading.pack(pady=5)

        # Activity log
        log_frame = tk.Frame(self.root)
        log_frame.pack(fill="both", expand=True, padx=25, pady=10)

        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side="right", fill="y")

        self.log_box = tk.Text(
            log_frame,
            height=12,
            font=("Consolas", 9),
            state="disabled",
            yscrollcommand=scrollbar.set
        )
        self.log_box.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.config(command=self.log_box.yview)

        self.add_log("Smart File Organizer started.")
        self.add_log("Please select a folder.")

    def browse_folder(self):

        folder = filedialog.askdirectory(
            title="Select Folder to Organize"
        )

        if folder:
            self.selected_folder.set(folder)
            self.add_log(f"Selected folder: {folder}")

    def add_log(self, message):

        self.log_box.config(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def start_organizing(self):

        folder = self.selected_folder.get().strip()

        if not folder:
            messagebox.showwarning(
                "Warning",
                "Please select a folder first."
            )
            return

        if not Path(folder).is_dir():
            messagebox.showerror(
                "Error",
                "Selected folder does not exist."
            )
            return

        if not messagebox.askyesno(
            "Confirm",
            "Files in this folder will be moved into category folders. Continue?"
        ):
            return

        self.progress.start(10)
        self.root.update_idletasks()

        try:
            result = organize_files(folder)

            self.result_label.config(
                text=(
                    f"Moved: {result['moved']} | "
                    f"Skipped: {result['skipped']} | "
                    f"Errors: {len(result['errors'])}"
                )
            )

            self.add_log(f"Organization completed: {folder}")
            self.add_log(
                f"Moved: {result['moved']}, "
                f"Skipped: {result['skipped']}, "
                f"Errors: {len(result['errors'])}"
            )

            for error in result["errors"]:
                self.add_log(error)

            messagebox.showinfo(
                "Completed",
                f"Organization completed!\n\n"
                f"Moved: {result['moved']}\n"
                f"Skipped: {result['skipped']}\n"
                f"Errors: {len(result['errors'])}"
            )

        except Exception as error:
            messagebox.showerror("Error", str(error))
            self.add_log(f"ERROR: {error}")

        finally:
            self.progress.stop()

    def undo_files(self):

        folder = self.selected_folder.get().strip()

        if not folder:
            messagebox.showwarning(
                "Warning",
                "Please select a folder first."
            )
            return

        if not Path(folder).is_dir():
            messagebox.showerror(
                "Error",
                "Selected folder does not exist."
            )
            return

        if not messagebox.askyesno(
            "Confirm Undo",
            "Do you want to restore the files to their original locations?"
        ):
            return

        self.progress.start(10)
        self.root.update_idletasks()

        try:
            result = undo_organization(folder)

            self.result_label.config(
                text=(
                    f"Restored: {result['restored']} | "
                    f"Errors: {len(result['errors'])}"
                )
            )

            self.add_log(
                f"Undo completed. Restored: {result['restored']}"
            )

            for error in result["errors"]:
                self.add_log(error)

            messagebox.showinfo(
                "Undo Completed",
                f"Files restored: {result['restored']}\n"
                f"Errors: {len(result['errors'])}"
            )

        except Exception as error:
            messagebox.showerror("Undo Error", str(error))
            self.add_log(f"UNDO ERROR: {error}")

        finally:
            self.progress.stop()

    def scan_duplicates(self):

        folder = self.selected_folder.get().strip()

        if not folder:
            messagebox.showwarning(
                "Warning",
                "Please select a folder first."
            )
            return

        if not Path(folder).is_dir():
            messagebox.showerror(
                "Error",
                "Selected folder does not exist."
            )
            return

        self.progress.start(10)
        self.root.update_idletasks()

        try:
            result = find_duplicate_files(folder)
            export_button = messagebox.askyesno(
                "Export Report",
                "Do you want to save the duplicate report as a CSV file?"
            )

            if export_button:
                self.export_duplicate_report(result)

            groups = result["duplicate_groups"]

            self.add_log("Duplicate scan completed.")
            self.add_log(
                f"Duplicate groups: {result['total_duplicate_groups']}"
            )
            self.add_log(
                f"Extra duplicate files: {result['total_duplicate_files']}"
            )

            for group in groups:
                self.add_log("Duplicate group:")

                for file_path in group["files"]:
                    self.add_log(f"  {file_path}")

            for error in result["errors"]:
                self.add_log(error)

            messagebox.showinfo(
                "Duplicate Scan Completed",
                f"Duplicate groups: {result['total_duplicate_groups']}\n"
                f"Extra duplicate files: {result['total_duplicate_files']}\n"
                f"Errors: {len(result['errors'])}"
            )

        except Exception as error:
            messagebox.showerror("Scan Error", str(error))

        finally:
            self.progress.stop()
    def export_duplicate_report(self, result):

        save_path = filedialog.asksaveasfilename(
            title="Save Duplicate Report",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="duplicate_report.csv"
        )

        if not save_path:
            return

        try:
            with open(save_path, "w", newline="", encoding="utf-8-sig") as csvfile:

                writer = csv.writer(csvfile)

                writer.writerow([
                    "Duplicate Group",
                    "File Path",
                    "Total Files in Group"
                ])

                for group_number, group in enumerate(result["duplicate_groups"], start=1):

                    for file_path in group["files"]:
                        writer.writerow([
                            group_number,
                            file_path,
                            group["count"]
                        ])

            messagebox.showinfo(
                "Report Saved",
                f"Duplicate report saved successfully:\n{save_path}"
            )

            self.add_log(f"Duplicate report saved: {save_path}")

        except OSError as error:
            messagebox.showerror("Export Error", str(error))
    def search_file(self):

        folder = self.selected_folder.get().strip()
        filename = self.search_entry.get().strip()

        if not folder:
            messagebox.showwarning(
                "Warning",
                "Please select a folder first."
            )
            return

        if not filename:
            messagebox.showwarning(
                "Warning",
                "Please enter a file name."
            )
            return

        results = []

        for file_path in Path(folder).rglob("*"):
            if file_path.is_file() and filename.lower() in file_path.name.lower():
                results.append(str(file_path))

        if results:
            messagebox.showinfo(
                "Search Results",
                "\n\n".join(results)
            )
            self.add_log(f"Search completed. Found {len(results)} file(s).")
        else:
            messagebox.showinfo(
                "Search Results",
                "No matching file found."
            )
            self.add_log("No matching file found.")