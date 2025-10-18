import ast
import re

class ComplexityAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.loop_stack = []
        self.max_depth = 0
        self.has_logarithmic = False
        self.recursive_functions = set()
        self.current_function = None
        self.recursive_call_count = {}
        self.recursive_patterns = []
        self.sequential_loops = 0
        self.explanations = []
        self.keywords = []  # function / variable name hints

    # ---------- FUNCTION & CALL ----------
    def visit_FunctionDef(self, node):
        prev = self.current_function
        self.current_function = node.name
        self.keywords.append(node.name.lower())
        self.recursive_call_count[node.name] = 0
        self.explanations.append(f"🔹 Analyzing function '{node.name}'")
        self.generic_visit(node)
        self.current_function = prev

    def visit_Call(self, node):
        # Self recursion
        if isinstance(node.func, ast.Name) and node.func.id == self.current_function:
            self.recursive_functions.add(self.current_function)
            self.recursive_call_count[self.current_function] += 1
            pattern = self._detect_argument_pattern(node)
            if pattern:
                self.recursive_patterns.append(pattern)
            self.explanations.append(
                f"🌀 Recursive call in '{self.current_function}' "
                f"(#{self.recursive_call_count[self.current_function]}, pattern {pattern})"
            )

        # Function name hints (bfs, dfs, merge_sort, quicksort ...)
        if isinstance(node.func, ast.Name):
            self.keywords.append(node.func.id.lower())

        self.generic_visit(node)

    def _detect_argument_pattern(self, node):
        """Identify recursion argument modification pattern (n-1, n/2, etc.)"""
        if not node.args:
            return None
        arg = node.args[0]
        if isinstance(arg, ast.BinOp):
            if isinstance(arg.op, ast.Sub) and isinstance(arg.right, ast.Constant):
                return f"n-{arg.right.value}"
            if isinstance(arg.op, (ast.Div, ast.FloorDiv)) and isinstance(arg.right, ast.Constant):
                return f"n/{arg.right.value}"
        return None

    # ---------- LOOP DETECTION ----------
    def visit_For(self, node):
        self._mark_loop(node, "for")
        self.generic_visit(node)
        self.loop_stack.pop()

    def visit_While(self, node):
        if self._is_logarithmic_pattern(node):
            self.has_logarithmic = True
            self.explanations.append("🧩 Logarithmic pattern detected in while-loop")
        self._mark_loop(node, "while")
        self.generic_visit(node)
        self.loop_stack.pop()

    def _mark_loop(self, node, typ):
        if self.loop_stack:
            depth = len(self.loop_stack) + 1
            self.explanations.append(f"➡️ Nested {typ}-loop at depth {depth}")
        else:
            self.sequential_loops += 1
            self.explanations.append(f"➡️ Top-level {typ}-loop")
        self.loop_stack.append(node)
        self.max_depth = max(self.max_depth, len(self.loop_stack))

    def _is_logarithmic_pattern(self, node):
        """Detect halving or binary-search-like while loops."""
        try:
            code_str = ast.unparse(node).lower()
        except Exception:
            return False
        if any(p in code_str.replace(" ", "") for p in ["//=", "/=", "*=2", "i*=2"]):
            return True
        # binary search mid pattern
        if "mid" in code_str and "//2" in code_str and ("low" in code_str or "high" in code_str):
            return True
        return False


# ---------- MAIN ANALYSIS ----------
def analyze_time_complexity(code):
    tree = ast.parse(code)
    analyzer = ComplexityAnalyzer()
    analyzer.visit(tree)

    exp = analyzer.explanations.copy()
    depth = analyzer.max_depth
    has_log = analyzer.has_logarithmic
    rec_funcs = analyzer.recursive_functions
    patterns = analyzer.recursive_patterns
    keywords = " ".join(analyzer.keywords)

    # ---- Named algorithm hints ----
    name_based = _detect_named_algorithm(keywords)
    if name_based:
        exp.append(f"🔖 Recognized algorithm pattern: {name_based['name']}")
        estimated = name_based["complexity"]
        exp.append(f"📚 Known algorithm complexity: {estimated}")
        exp.append(f"📈 Final estimated complexity: {estimated}")
        return {"estimated_complexity": estimated, "explanation_steps": exp}

    # ---- Recursion-based ----
    if rec_funcs:
        func = next(iter(rec_funcs))
        call_count = analyzer.recursive_call_count.get(func, 1)
        exp.append(f"🔁 Recursion detected ({call_count} recursive calls per frame).")

        if "n-1" in patterns and "n-2" in patterns:
            estimated = "O(2^n)"  # Fibonacci
        elif any("n!" in p for p in patterns) or "permute" in keywords:
            estimated = "O(n!)"
        elif any("n/2" in p for p in patterns):
            estimated = "O(n log n)" if call_count >= 2 else "O(log n)"
        elif any("n-1" in p for p in patterns):
            estimated = "O(n)"
        elif call_count >= 2:
            estimated = "O(n log n)"
        else:
            estimated = "O(n)"
    else:
        # ---- Loop-based ----
        if has_log and depth >= 1:
            estimated = "O(n log n)"
        elif has_log:
            estimated = "O(log n)"
        elif depth == 0:
            estimated = "O(1)"
        elif depth == 1:
            estimated = "O(n)"
        elif depth == 2:
            estimated = "O(n^2)"
        elif depth == 3:
            estimated = "O(n^3)"
        else:
            estimated = f"O(n^{depth})" if depth > 0 else "O(?)"

    exp.append(f"📈 Final estimated complexity: {estimated}")
    return {"estimated_complexity": estimated, "explanation_steps": exp}


# ---------- NAME-BASED RECOGNITION ----------
def _detect_named_algorithm(text):
    """Recognize common algorithm names and map known complexities."""
    table = {
        r"binary[_ ]?search": ("Binary Search", "O(log n)"),
        r"merge[_ ]?sort": ("Merge Sort", "O(n log n)"),
        r"quick[_ ]?sort": ("Quick Sort", "O(n log n) average / O(n²) worst"),
        r"heap[_ ]?sort": ("Heap Sort", "O(n log n)"),
        r"insertion[_ ]?sort": ("Insertion Sort", "O(n²)"),
        r"selection[_ ]?sort": ("Selection Sort", "O(n²)"),
        r"bubble[_ ]?sort": ("Bubble Sort", "O(n²)"),
        r"counting[_ ]?sort": ("Counting Sort", "O(n + k)"),
        r"radix[_ ]?sort": ("Radix Sort", "O(nk)"),
        r"bfs|breadth[_ ]?first": ("Breadth-First Search", "O(V + E)"),
        r"dfs|depth[_ ]?first": ("Depth-First Search", "O(V + E)"),
        r"dijkstra": ("Dijkstra", "O(E log V)"),
        r"kruskal": ("Kruskal", "O(E log V)"),
        r"prim": ("Prim", "O(E log V)"),
        r"floyd|warshall": ("Floyd–Warshall", "O(V³)"),
        r"bellman": ("Bellman–Ford", "O(VE)"),
        r"knapsack": ("Knapsack DP", "O(nW)"),
        r"lcs|longest[_ ]?common": ("Longest Common Subsequence", "O(n²)"),
        r"matrix[_ ]?mult": ("Matrix Multiplication", "O(n³)"),
        r"fibonacci": ("Fibonacci (recursive)", "O(2^n)"),
        r"factorial": ("Factorial recursion", "O(n)"),
        r"permute|permutation": ("Permutation generation", "O(n!)")
    }
    for pattern, (name, comp) in table.items():
        if re.search(pattern, text):
            return {"name": name, "complexity": comp}
    return None


# ---------- CASE ESTIMATION ----------
def estimate_cases(code):
    tree = ast.parse(code)
    early_break = False
    conditional_return = False

    class CaseVisitor(ast.NodeVisitor):
        def visit_Break(self, node):
            nonlocal early_break
            early_break = True
        def visit_Return(self, node):
            nonlocal conditional_return
            conditional_return = True

    CaseVisitor().visit(tree)
    res = analyze_time_complexity(code)
    base = res["estimated_complexity"]

    if early_break or conditional_return:
        return {"Best Case": "O(1)", "Average Case": base, "Worst Case": base}
    else:
        return {"Best Case": base, "Average Case": base, "Worst Case": base}
