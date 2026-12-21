import math
import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt

def parse_polynomial(expr):
    cleaned = expr.replace(" ", "").replace("**", "^").replace("*", "")
    if not cleaned:
        raise ValueError("empty input")

    if cleaned[0] != "-":
        cleaned = "+" + cleaned
    cleaned = cleaned.replace("-", "+-")
    raw_terms = [t for t in cleaned.split("+") if t]

    poly = {}
    for term in raw_terms:
        if "x" not in term:
            coeff = float(term)
            power = 0
        else:
            parts = term.split("x")
            c_str = parts[0]
            if c_str in ("", "+"):
                coeff = 1.0
            elif c_str == "-":
                coeff = -1.0
            else:
                coeff = float(c_str)

            if len(parts) > 1 and parts[1].startswith("^"):
                power = int(parts[1][1:])
            else:
                power = 1

        poly[power] = poly.get(power, 0.0) + coeff

    return {p: c for p, c in poly.items() if abs(c) > 1e-12}

def format_polynomial(poly, is_integral=False):
    if not poly:
        return "C" if is_integral else "0"

    terms = []
    for p in sorted(poly.keys(), reverse=True):
        c = poly[p]
        if abs(c) < 1e-10:
            continue

        sign = " - " if c < 0 else " + "
        abs_c = abs(c)
        c_str = f"{int(abs_c)}" if abs_c.is_integer() else f"{abs_c:.3f}"

        if p == 0:
            term_str = c_str
        elif p == 1:
            term_str = "x" if abs(abs_c - 1.0) < 1e-9 else f"{c_str}x"
        else:
            term_str = f"x^{p}" if abs(abs_c - 1.0) < 1e-9 else f"{c_str}x^{p}"

        if not terms:
            terms.append(f"-{term_str}" if c < 0 else term_str)
        else:
            terms.append(f"{sign}{term_str}")

    out = "".join(terms) if terms else "0"
    return f"{out} + C" if is_integral else out

def evaluate_poly(poly, x_val):
    return sum(c * (x_val ** p) for p, c in poly.items())

def differentiate_poly(poly):
    deriv = {}
    for p, c in poly.items():
        if p > 0:
            deriv[p - 1] = c * p
    return deriv

def integrate_poly(poly):
    integral = {}
    for p, c in poly.items():
        integral[p + 1] = c / (p + 1)
    return integral

def find_real_roots(poly, x_min=-50.0, x_max=50.0, steps=4000):
    if not poly:
        return []

    deg = max(poly.keys())
    if deg == 0:
        return []

    if deg == 1:
        a = poly.get(1, 0.0)
        b = poly.get(0, 0.0)
        return [-b / a] if abs(a) > 1e-12 else []

    if deg == 2:
        a = poly.get(2, 0.0)
        b = poly.get(1, 0.0)
        c = poly.get(0, 0.0)
        disc = b**2 - 4 * a * c
        if disc < -1e-9:
            return []
        elif abs(disc) <= 1e-9:
            return [-b / (2 * a)]
        else:
            r1 = (-b - math.sqrt(disc)) / (2 * a)
            r2 = (-b + math.sqrt(disc)) / (2 * a)
            return sorted([r1, r2])

    roots = []
    dx = (x_max - x_min) / steps
    prev_x = x_min
    prev_y = evaluate_poly(poly, prev_x)

    for i in range(1, steps + 1):
        curr_x = x_min + i * dx
        curr_y = evaluate_poly(poly, curr_x)

        if abs(curr_y) < 1e-10:
            roots.append(curr_x)
        elif prev_y * curr_y < 0:
            lo, hi = prev_x, curr_x
            for _ in range(50):
                mid = 0.5 * (lo + hi)
                f_mid = evaluate_poly(poly, mid)
                if evaluate_poly(poly, lo) * f_mid <= 0:
                    hi = mid
                else:
                    lo = mid
            roots.append(0.5 * (lo + hi))

        prev_x, prev_y = curr_x, curr_y

    unique_roots = []
    for r in sorted(roots):
        if not unique_roots or abs(r - unique_roots[-1]) > 1e-4:
            unique_roots.append(r)
    return unique_roots

def compute_true_area(poly, integral_poly, a, b):
    if a == b:
        return 0.0
    low, high = min(a, b), max(a, b)
    roots = [r for r in find_real_roots(poly, low, high) if low < r < high]
    bounds = [low] + roots + [high]

    area = 0.0
    for i in range(len(bounds) - 1):
        x1, x2 = bounds[i], bounds[i + 1]
        seg = evaluate_poly(integral_poly, x2) - evaluate_poly(integral_poly, x1)
        area += abs(seg)
    return area

def on_differentiate():
    try:
        expr_input = entry_func.get()
        f_poly = parse_polynomial(expr_input)
        f1_poly = differentiate_poly(f_poly)
        f2_poly = differentiate_poly(f1_poly)
        crit_x_list = find_real_roots(f1_poly)

        lines = [
            "--- DERIVATIVES ---",
            f"f(x)   = {format_polynomial(f_poly)}",
            f"f'(x)  = {format_polynomial(f1_poly)}",
            f"f''(x) = {format_polynomial(f2_poly)}"
        ]

        x_str = entry_x.get().strip()
        if x_str:
            x_val = float(x_str)
            lines.append("")
            lines.append(f"--- AT x = {x_val} ---")
            lines.append(f"f({x_val})   = {evaluate_poly(f_poly, x_val):.4f}")
            lines.append(f"f'({x_val})  = {evaluate_poly(f1_poly, x_val):.4f}")
            lines.append(f"f''({x_val}) = {evaluate_poly(f2_poly, x_val):.4f}")

        lines.append("")
        lines.append("--- STATIONARY POINTS ---")
        if not crit_x_list:
            lines.append("None")
        else:
            for sx in crit_x_list:
                sy = evaluate_poly(f_poly, sx)
                d2_val = evaluate_poly(f2_poly, sx)
                if d2_val > 1e-6:
                    nature = f"Local Min (f''={d2_val:.2f} > 0)"
                elif d2_val < -1e-6:
                    nature = f"Local Max (f''={d2_val:.2f} < 0)"
                else:
                    left_s = evaluate_poly(f1_poly, sx - 0.01)
                    right_s = evaluate_poly(f1_poly, sx + 0.01)
                    if left_s > 0 and right_s < 0:
                        nature = "Local Max (sign + to -)"
                    elif left_s < 0 and right_s > 0:
                        nature = "Local Min (sign - to +)"
                    else:
                        nature = "Point of Inflection"
                lines.append(f"({sx:.2f}, {sy:.2f}) -> {nature}")

        diff_output.set("\n".join(lines))

        # plot curve + stationary points
        focus = crit_x_list if crit_x_list else [-2.0, 2.0]
        x_start, x_end = min(focus) - 2.0, max(focus) + 2.0
        xs = [x_start + i * (x_end - x_start) / 400 for i in range(401)]
        ys = [evaluate_poly(f_poly, val) for val in xs]

        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.plot(xs, ys, color="#2563eb", linewidth=2, label=f"f(x) = {format_polynomial(f_poly)}")
        ax.axhline(0, color="black", linewidth=0.9)
        ax.axvline(0, color="black", linewidth=0.9)

        for sx in crit_x_list:
            sy = evaluate_poly(f_poly, sx)
            ax.scatter([sx], [sy], color="#dc2626", s=60, zorder=5)
            ax.annotate(f"({sx:.2f}, {sy:.2f})", (sx, sy), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=8.5)

        ax.grid(True, linestyle="--", alpha=0.35)
        ax.legend(loc="best", fontsize=8.5)
        plt.tight_layout()
        plt.show()

    except Exception as e:
        messagebox.showerror("Input Error", f"Check your function or x value.\n({e})")

def on_integrate():
    try:
        expr_input = entry_func.get()
        f_poly = parse_polynomial(expr_input)
        int_poly = integrate_poly(f_poly)

        lines = [
            "--- INTEGRATION & AREA ---",
            f"∫ f(x) dx = {format_polynomial(int_poly, is_integral=True)}"
        ]

        a_str = entry_a.get().strip()
        b_str = entry_b.get().strip()
        has_limits = bool(a_str and b_str)

        if has_limits:
            limit_a = float(a_str)
            limit_b = float(b_str)
            def_int = evaluate_poly(int_poly, limit_b) - evaluate_poly(int_poly, limit_a)
            geo_area = compute_true_area(f_poly, int_poly, limit_a, limit_b)
            lines.append(f"Definite [{limit_a}, {limit_b}] = {def_int:.4f}")
            lines.append(f"Total Area          = {geo_area:.4f} units^2")

        int_output.set("\n".join(lines))

        # plot curve + shaded area if limits given
        focus = [float(a_str), float(b_str)] if has_limits else [-2.0, 2.0]
        x_start, x_end = min(focus) - 1.5, max(focus) + 1.5
        xs = [x_start + i * (x_end - x_start) / 400 for i in range(401)]
        ys = [evaluate_poly(f_poly, val) for val in xs]

        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.plot(xs, ys, color="#2563eb", linewidth=2, label=f"f(x) = {format_polynomial(f_poly)}")
        ax.axhline(0, color="black", linewidth=0.9)
        ax.axvline(0, color="black", linewidth=0.9)

        if has_limits:
            low_l, high_l = min(float(a_str), float(b_str)), max(float(a_str), float(b_str))
            xs_shade = [low_l + i * (high_l - low_l) / 200 for i in range(201)]
            ys_shade = [evaluate_poly(f_poly, val) for val in xs_shade]
            ax.fill_between(xs_shade, ys_shade, 0, where=[y >= 0 for y in ys_shade], color="#60a5fa", alpha=0.45, interpolate=True)
            ax.fill_between(xs_shade, ys_shade, 0, where=[y < 0 for y in ys_shade], color="#f87171", alpha=0.45, interpolate=True)

        ax.grid(True, linestyle="--", alpha=0.35)
        ax.legend(loc="best", fontsize=8.5)
        plt.tight_layout()
        plt.show()

    except Exception as e:
        messagebox.showerror("Input Error", f"Check your function or limits.\n({e})")

root = tk.Tk()
root.title("SymCalc - A-Level Calculus Solver")

tk.Label(root, text="Function f(x):", font=("Arial", 12, "bold")).pack(pady=(10, 2))
entry_func = tk.Entry(root, font=("Arial", 13), width=28)
entry_func.pack(pady=4)

# Differentiation section
frame_diff = tk.Frame(root)
frame_diff.pack(pady=(8, 2))
tk.Label(frame_diff, text="x (optional):", font=("Arial", 11)).pack(side=tk.LEFT, padx=4)
entry_x = tk.Entry(frame_diff, font=("Arial", 11), width=8)
entry_x.pack(side=tk.LEFT, padx=4)
tk.Button(frame_diff, text="Differentiate", font=("Arial", 11, "bold"), bg="#2563eb", fg="white", command=on_differentiate).pack(side=tk.LEFT, padx=8)

diff_output = tk.StringVar(value="Tap Differentiate for f'(x), f''(x), and local max/min.")
tk.Label(root, textvariable=diff_output, font=("Courier", 10), justify="left", bg="#f3f4f6", padx=10, pady=8).pack(padx=12, pady=4, fill="both")

# Integration section
frame_int = tk.Frame(root)
frame_int.pack(pady=(8, 2))
tk.Label(frame_int, text="Lower a:", font=("Arial", 11)).pack(side=tk.LEFT, padx=3)
entry_a = tk.Entry(frame_int, font=("Arial", 11), width=6)
entry_a.pack(side=tk.LEFT, padx=3)
tk.Label(frame_int, text="Upper b:", font=("Arial", 11)).pack(side=tk.LEFT, padx=3)
entry_b = tk.Entry(frame_int, font=("Arial", 11), width=6)
entry_b.pack(side=tk.LEFT, padx=3)
tk.Button(frame_int, text="Integrate", font=("Arial", 11, "bold"), bg="#059669", fg="white", command=on_integrate).pack(side=tk.LEFT, padx=8)

int_output = tk.StringVar(value="Enter limits (optional) and tap Integrate for integral & area.")
tk.Label(root, textvariable=int_output, font=("Courier", 10), justify="left", bg="#f3f4f6", padx=10, pady=8).pack(padx=12, pady=4, fill="both")

root.mainloop()