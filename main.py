import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from PIL import Image, ImageTk
from analyzer import analyze_time_complexity, estimate_cases
from ast_graph import draw_ast
import requests
import threading
import os

# LM Studio Configuration
LMSTUDIO_API_URL = "http://127.0.0.1:8085/v1/chat/completions"


def fetch_deep_explanation(code, callback):
    """Fetch detailed complexity explanation from LM Studio asynchronously."""
    def worker():
        try:
            headers = {"Content-Type": "application/json"}
            payload = {
                "model": "local-model",
                "messages": [
                    {"role": "system", "content": "You are an expert in Python code analysis. Explain the time complexity of the following code:"},
                    {"role": "user", "content": f"Analyze time complexity for this Python code:\n\n{code}"}
                ],
                "temperature": 0.2,
                "max_tokens": 2000,
                "stream": False
            }
            response = requests.post(LMSTUDIO_API_URL, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            explanation_text = data["choices"][0]["message"]["content"]
        except requests.exceptions.ConnectionError:
            explanation_text = "❌ Failed to connect to LM Studio. Please make sure it’s running on http://127.0.0.1:8085"
        except requests.exceptions.Timeout:
            explanation_text = "⏳ Request to LM Studio timed out. The model might be busy."
        except Exception as e:
            explanation_text = f"⚠️ Failed to fetch deep explanation:\n{str(e)}"
        callback(explanation_text)

    threading.Thread(target=worker, daemon=True).start()


class AnimatedExplanationApp:
    def __init__(self, root):
        self.root = root
        root.title("🧠 Time Complexity Analyzer + AST Visualizer")
        root.geometry("1550x900")
        root.configure(bg="#f5f5f5")

        # ---- Layout using PanedWindow for side-by-side views ----
        main_pane = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashwidth=5, bg="#d0d0d0")
        main_pane.pack(fill="both", expand=True)

        # LEFT SIDE - Code Input and Controls
        left_frame = tk.Frame(main_pane, bg="#f5f5f5", padx=10, pady=10)
        main_pane.add(left_frame, width=800)

        # RIGHT SIDE - AST Visualization
        right_frame = tk.Frame(main_pane, bg="#eef7ff", padx=10, pady=10)
        main_pane.add(right_frame)

        # ----- Left UI -----
        tk.Label(left_frame, text="🔹 Enter Python Code:", font=("Segoe UI", 12, "bold"), bg="#f5f5f5").pack(anchor="w")
        self.code_input = scrolledtext.ScrolledText(left_frame, width=90, height=20, font=("Consolas", 10))
        self.code_input.pack(pady=5, fill="x")

        btn_frame = tk.Frame(left_frame, bg="#f5f5f5")
        btn_frame.pack(pady=8)
        tk.Button(btn_frame, text="▶ Analyze", font=("Segoe UI", 11), command=self.start_animation).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text="📊 Show Table", font=("Segoe UI", 11), command=self.show_table).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text="🧩 AST Graph", font=("Segoe UI", 11), command=self.show_ast_graph).pack(side=tk.LEFT, padx=6)
        tk.Button(btn_frame, text="🤖 Deep Explain", font=("Segoe UI", 11), command=self.request_deep_explanation).pack(side=tk.LEFT, padx=6)

        self.progress_label = tk.Label(left_frame, text="", font=("Segoe UI", 10), bg="#f5f5f5")
        self.progress_label.pack(pady=3)

        tk.Label(left_frame, text="🔍 Animated Explanation:", font=("Segoe UI", 12, "bold"), bg="#f5f5f5").pack(anchor="w", pady=(10, 0))
        self.result_output = scrolledtext.ScrolledText(left_frame, width=90, height=12, state='disabled', font=("Consolas", 10), bg="#ffffff")
        self.result_output.pack(pady=5)

        tk.Label(left_frame, text="📈 Complexity Cases Table:", font=("Segoe UI", 12, "bold"), bg="#f5f5f5").pack(anchor="w", pady=(10, 0))
        self.table = ttk.Treeview(left_frame, columns=("Case", "Time Complexity"), show='headings', height=4)
        self.table.heading("Case", text="Case")
        self.table.heading("Time Complexity", text="Time Complexity")
        self.table.column("Case", width=120, anchor=tk.CENTER)
        self.table.column("Time Complexity", width=200, anchor=tk.CENTER)
        self.table.pack(fill="x", pady=5)

        tk.Label(left_frame, text="🤖 LM Studio Explanation:", font=("Segoe UI", 12, "bold"), bg="#f5f5f5").pack(anchor="w", pady=(10, 0))
        self.deep_explanation_output = scrolledtext.ScrolledText(left_frame, width=90, height=10, state='disabled', font=("Consolas", 10), bg="#eef7ff")
        self.deep_explanation_output.pack(pady=5, fill="x")

        # ----- Right (AST Graph Display) -----
        tk.Label(right_frame, text="🧬 Abstract Syntax Tree (AST)", font=("Segoe UI", 13, "bold"), bg="#eef7ff").pack(anchor="center", pady=(0, 5))
        self.ast_canvas = tk.Label(right_frame, bg="#eef7ff")
        self.ast_canvas.pack(fill="both", expand=True)

        # Animation state
        self.explanation_steps = []
        self.current_index = 0
        self.animating = False

    # ---------- Main Functionalities ----------
    def start_animation(self):
        """Analyze code and start explanation animation."""
        code = self.code_input.get("1.0", tk.END).strip()
        if not code:
            messagebox.showwarning("Input Required", "Please enter Python code first.")
            return
        try:
            analysis = analyze_time_complexity(code)
            self.explanation_steps = [f"Estimated Complexity: {analysis['estimated_complexity']}"] + analysis['explanation_steps']
            self.current_index = 0

            self.result_output.config(state='normal')
            self.result_output.delete("1.0", tk.END)
            self.result_output.config(state='disabled')

            self.progress_label.config(text=f"Step 0 of {len(self.explanation_steps)}")
            self.animating = True
            self.animate_step()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to analyze code:\n{e}")

    def animate_step(self):
        if not self.animating:
            return
        if self.current_index < len(self.explanation_steps):
            line = self.explanation_steps[self.current_index]
            self.result_output.config(state='normal')
            self.result_output.insert(tk.END, line + "\n")
            self.result_output.config(state='disabled')
            self.result_output.see(tk.END)
            self.current_index += 1
            self.progress_label.config(text=f"Step {self.current_index} of {len(self.explanation_steps)}")
            self.root.after(800, self.animate_step)
        else:
            self.animating = False
            self.progress_label.config(text="✅ Animation completed!")

    def show_table(self):
        """Show Best/Average/Worst case table."""
        code = self.code_input.get("1.0", tk.END)
        try:
            table_data = estimate_cases(code)
            for row in self.table.get_children():
                self.table.delete(row)
            for case, comp in table_data.items():
                self.table.insert("", tk.END, values=(case, comp))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate complexity table:\n{e}")

    def request_deep_explanation(self):
        """Ask LM Studio for a deep, natural-language explanation."""
        code = self.code_input.get("1.0", tk.END).strip()
        if not code:
            messagebox.showwarning("Input Required", "Please enter Python code to analyze.")
            return
        self.deep_explanation_output.config(state='normal')
        self.deep_explanation_output.delete("1.0", tk.END)
        self.deep_explanation_output.insert(tk.END, "🔄 Fetching deep explanation from LM Studio...\n")
        self.deep_explanation_output.config(state='disabled')

        def callback(result_text):
            self.root.after(0, self.display_deep_explanation, result_text)
        fetch_deep_explanation(code, callback)

    def display_deep_explanation(self, text):
        self.deep_explanation_output.config(state='normal')
        self.deep_explanation_output.delete("1.0", tk.END)
        self.deep_explanation_output.insert(tk.END, text)
        self.deep_explanation_output.config(state='disabled')

    def show_ast_graph(self):
        """Generate and display AST image for the given code."""
        code = self.code_input.get("1.0", tk.END).strip()
        if not code:
            messagebox.showwarning("Input Required", "Please enter Python code first.")
            return
        try:
            filename = draw_ast(code, "ast_graph_output")
            image = Image.open(filename)
            image = image.resize((700, 700), Image.LANCZOS)
            self.ast_image = ImageTk.PhotoImage(image)
            self.ast_canvas.config(image=self.ast_image)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to draw AST graph:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AnimatedExplanationApp(root)
    root.mainloop()
