# time-complexity-analyzer-gui


# 🧠 Time Complexity Analyzer + AST Visualizer

A **Python-based GUI tool** for analyzing and **visualizing the time complexity** of Python code — complete with animated explanations, complexity tables, and AST (Abstract Syntax Tree) graph visualization.

> ⚙️ Built with `Tkinter`, `Graphviz`, and `PIL` — integrated with **LM Studio** for local AI-powered deep explanations.

---

## 🚀 Features

| Feature | Description |
|----------|-------------|
| 🔍 **Static Time Complexity Analysis** | Detects loops, recursion, and logarithmic patterns using Python’s AST. |
| 🧩 **AST Graph Visualization** | Generates an Abstract Syntax Tree of any Python code using `graphviz`. |
| 🎬 **Animated Explanation** | Step-by-step animated breakdown of complexity reasoning. |
| 📊 **Complexity Table** | Displays Best, Average, and Worst case estimates. |
| 🤖 **AI Deep Explanation (LM Studio)** | Fetches a natural language explanation from a local AI model via HTTP. |
| 💡 **Name-Based Algorithm Recognition** | Automatically detects known algorithms (e.g., Merge Sort, BFS) and their standard complexities. |

---

## 🏗️ Project Structure

```

📂 time-complexity-analyzer
│
├── main.py # GUI and main application logic
├── analyzer.py # Core complexity analysis engine (AST-based)
├── ast_graph.py # AST graph builder using graphviz
├── requirements.txt # Dependencies (optional, add below)
└── README.md # You are here

````

---

## 🧩 Installation

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/time-complexity-analyzer.git
cd time-complexity-analyzer
````

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate  # (Windows: venv\Scripts\activate)
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Example `requirements.txt`:

```text
tk
pillow
graphviz
requests
```

> ⚠️ You must also have [Graphviz](https://graphviz.org/download/) installed and added to your system PATH.

---

## 🤖 LM Studio Integration (Optional but Powerful)

To use the **AI Deep Explanation** feature:

1. Install [LM Studio](https://lmstudio.ai/).

2. Run a local model (e.g., Qwen, Mistral, or Llama) on:

    ```
    http://127.0.0.1:8085
    ```

3. The app will automatically send the code snippet to the local endpoint and display the AI’s explanation in the interface.


> If LM Studio is not running, the app will handle it gracefully with a warning message.

---

## 🧠 How It Works

1. You paste a Python code snippet.

2. The analyzer parses the AST and detects:

    - Loop nesting depth (`O(n)`, `O(n²)`, `O(n³)`…)

    - Recursion patterns (`O(2^n)`, `O(n log n)`…)

    - Logarithmic operations (`/=2`, `*=2`, binary search)

3. A step-by-step animated reasoning is shown.

4. Optionally, the AI model expands the explanation with natural language reasoning.


---

## 📈 Example

```python
def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
```

**Output:**

```
🔹 Analyzing function 'binary_search'
➡️ Top-level while-loop
🧩 Logarithmic pattern detected in while-loop
🔖 Recognized algorithm pattern: Binary Search
📚 Known algorithm complexity: O(log n)
📈 Final estimated complexity: O(log n)
```

---

## 🧰 Planned Improvements

This project is in **active development**.
Future roadmap includes:

- ✅ Better recursive pattern detection

- ✅ Improved accuracy for nested and sequential loops

- 🧠 Integration with local transformer models for symbolic reasoning

- 📊 Visual call stack for recursive functions

- 🧮 Support for space complexity analysis

- 🌐 Web version (Flask or Streamlit)

- 🧰 Exportable analysis reports (PDF/Markdown)


---

## 🧑‍💻 Contributing

Pull requests are welcome!
If you have ideas to improve the complexity estimation or visualization, feel free to open an issue or PR.

1. Fork the project

2. Create your feature branch

    ```bash
    git checkout -b feature/Improved-Recursion-Detection
    ```

3. Commit your changes

    ```bash
    git commit -m "Enhanced recursion depth detection"
    ```

4. Push and open a Pull Request 🚀


---

## 🧾 License

This project is released under the **MIT License**.
You’re free to use, modify, and distribute it for personal or educational purposes.

---

## 💬 Author

**Meysam Kheyrollahie**
🎓 Computer Engineering Student | 💻 AI & Algorithm Enthusiast
📧 [wwwmeysam08@gmail.com](mailto:wwwmeysam08@gmail.com)

