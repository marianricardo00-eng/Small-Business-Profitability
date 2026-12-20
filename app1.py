"""Small Business Profitability and Break-Even Analysis System (v2).

Standard-library Python 3 + Tkinter GUI for Windows (run: python app.py).
Sections: Dashboard, Calculator, What-if Analysis, Target Planner, and Summary.
"""

from datetime import datetime
from math import ceil
import math
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# ==============================================================================
# COLOR PALETTE & CONSTANTS
# ==============================================================================
NAVY = "#14233B"
BLUE = "#1769D2"
BLUE_DARK = "#0F55B5"
PALE_BLUE = "#EAF2FF"
BG = "#F3F6FB"
WHITE = "#FFFFFF"
TEXT = "#1D2939"
MUTED = "#667085"
GREEN = "#16834A"
RED = "#C0392B"
DARK_CARD = "#303846"
BORDER = "#E2E8F0"

# ==============================================================================
# CORE CALCULATION HELPERS & FORMATTERS
# ==============================================================================
def calculate_revenue(price: float, quantity: float) -> float:
    return price * quantity


def calculate_variable_cost(cost: float, quantity: float) -> float:
    return cost * quantity


def calculate_total_expenses(variable_cost: float, fixed_expenses: float) -> float:
    return variable_cost + fixed_expenses


def calculate_profit(revenue: float, expenses: float) -> float:
    return revenue - expenses


def calculate_profit_margin(profit: float, revenue: float) -> float:
    if revenue == 0:
        return 0.0
    return (profit / revenue) * 100.0


def calculate_break_even(fixed_expenses: float, price: float, cost: float):
    contribution = price - cost
    if contribution > 0:
        return ceil(fixed_expenses / contribution)
    if fixed_expenses == 0 and contribution >= 0:
        return 0
    return None


def calculate_target_quantity(fixed_expenses: float, target_profit: float, price: float, cost: float):
    contribution = price - cost
    if contribution <= 0:
        return None
    return ceil((fixed_expenses + target_profit) / contribution)


def money(value: float) -> str:
    return f"P{value:,.2f}"


def money_short(value: float) -> str:
    return f"P{value:,.0f}"


def safe_number(value: str, label: str, allow_zero: bool = True) -> float:
    raw = str(value).strip().replace(",", "")
    if raw == "":
        return 0.0
    try:
        number = float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a valid number.") from exc
    if math.isnan(number) or math.isinf(number):
        raise ValueError(f"{label} must be a finite number.")
    if number < 0 or (not allow_zero and number == 0):
        rule = "greater than zero" if not allow_zero else "zero or greater"
        raise ValueError(f"{label} must be {rule}.")
    return number


def safe_units(value: str, label: str) -> int:
    raw = str(value).strip().replace(",", "")
    if raw == "":
        return 0
    try:
        number = float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a whole number.") from exc
    if math.isnan(number) or math.isinf(number) or number < 0 or not number.is_integer():
        raise ValueError(f"{label} must be a non-negative whole number.")
    return int(number)


# ==============================================================================
# CVP BUNDLE COMPUTATION
# ==============================================================================
def _compute_cvp(
    price: float,
    var_cost: float,
    fixed_cost: float,
    qty: int,
    target: float,
) -> dict:
    cm = price - var_cost
    revenue = calculate_revenue(price, qty)
    var_total = calculate_variable_cost(var_cost, qty)
    total_exp = calculate_total_expenses(var_total, fixed_cost)
    profit = calculate_profit(revenue, total_exp)
    margin = calculate_profit_margin(profit, revenue)
    bep_units = calculate_break_even(fixed_cost, price, var_cost)
    target_units = calculate_target_quantity(fixed_cost, target, price, var_cost)

    if bep_units is None:
        status = "Invalid Margin (Price <= Cost)"
    elif profit > 0:
        status = "PROFITABLE"
    elif profit < 0:
        status = "OPERATING AT A LOSS"
    else:
        status = "AT BREAK-EVEN"

    return {
        "cm": cm,
        "revenue": revenue,
        "var_total": var_total,
        "fixed_cost": fixed_cost,
        "total_exp": total_exp,
        "profit": profit,
        "margin": margin,
        "bep_units": bep_units,
        "target_units": target_units,
        "target_revenue": (target_units * price) if target_units is not None else None,
        "status": status,
    }


# ==============================================================================
# MAIN TKINTER APPLICATION
# ==============================================================================
class ProfitabilityApp:
    """Small Business Profitability and Break-Even Analysis System."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Small Business Profitability and Break-Even Analysis System")
        self.root.geometry("1220x790")
        self.root.minsize(1020, 680)
        self.root.configure(bg=BG)

        self._init_variables()
        self.current_results: dict | None = None
        self.scenario_results: dict | None = None
        self.current_inputs: dict = {}
        self.trend_points: list[tuple[float, float]] = []
        self.breakdown: list[tuple[str, float]] = []
        self.scenario_history: list[str] = []
        self._resize_job: str | None = None

        self.page_frames: dict[str, tk.Frame] = {}
        self.nav_buttons: dict[str, tk.Button] = {}

        self._setup_style()
        self._build_shell()
        self._build_dashboard()
        self._build_calculator()
        self._build_what_if()
        self._build_target()
        self._build_summary()
        self._bind_canvas_resizes()

        self.show_page("Dashboard")
        self.recalculate(show_errors=False)

    def _init_variables(self) -> None:
        # Business & preset metadata (blank so the user inputs everything)
        self.preset_var = tk.StringVar(value="")
        self.owner_name_var = tk.StringVar(value="")
        self.business_name = tk.StringVar(value="")
        self.product_name = tk.StringVar(value="")
        self.business_type_var = tk.StringVar(value="")
        self.period_var = tk.StringVar(value="Monthly")

        # Dashboard view controls
        self.period_filter_var = tk.StringVar(value="This Month")
        self.cost_mode_var = tk.StringVar(value="Standard")

        # Main business inputs (blank so the user inputs everything)
        self.price_var = tk.StringVar(value="")
        self.var_cost_var = tk.StringVar(value="")
        self.fixed_cost_var = tk.StringVar(value="")
        self.qty_var = tk.StringVar(value="")

        # Expense breakdown shares (blank so the user inputs everything)
        self.rent_pct_var = tk.StringVar(value="")
        self.utilities_pct_var = tk.StringVar(value="")
        self.others_pct_var = tk.StringVar(value="")

        # What-if scenario inputs (blank so the user inputs everything)
        self.alt_price_var = tk.StringVar(value="")
        self.alt_var_cost_var = tk.StringVar(value="")
        self.alt_qty_var = tk.StringVar(value="")

        # Target profit input (blank so the user inputs everything)
        self.target_profit_var = tk.StringVar(value="")

    def _setup_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=6)
        style.configure("TEntry", padding=7)
        style.configure("TRadiobutton", background=WHITE, foreground=TEXT)
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", PALE_BLUE)], foreground=[("selected", TEXT)])

    def _build_shell(self) -> None:
        header = tk.Frame(self.root, bg=WHITE, height=76, highlightbackground=BORDER, highlightthickness=1)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg=WHITE)
        brand.pack(side="left", padx=22)
        tk.Label(brand, text="IE", bg=BLUE, fg=WHITE, font=("Segoe UI", 12, "bold"), padx=8, pady=4).pack(
            side="left", padx=(0, 10)
        )
        tk.Label(
            brand,
            text="SMALL BUSINESS\nPROFITABILITY SYSTEM",
            bg=WHITE,
            fg=NAVY,
            justify="left",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        nav = tk.Frame(header, bg=WHITE)
        nav.pack(side="right", padx=14)
        self.nav_names = ["Dashboard", "Calculator", "What-if Analysis", "Target Planner", "Summary"]
        for name in self.nav_names:
            btn = tk.Button(
                nav,
                text=name,
                command=lambda n=name: self.show_page(n),
                relief="flat",
                bd=0,
                padx=12,
                pady=11,
                bg=WHITE,
                fg=TEXT,
                activebackground=PALE_BLUE,
                activeforeground=BLUE,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            btn.pack(side="left", padx=2)
            self.nav_buttons[name] = btn

        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(fill="both", expand=True, padx=24, pady=18)

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=24, pady=(0, 10))
        tk.Label(
            footer,
            text="Academic IE Prototype • Standard library Tkinter • Results depend on user-provided assumptions",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 8),
        ).pack(side="left")

    # --------------------------------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------------------------------
    def _page_heading(self, parent: tk.Frame, title: str, subtitle: str) -> None:
        tk.Label(parent, text=title, bg=BG, fg=NAVY, font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 14))

    def _card(self, parent: tk.Frame, title: str | None = None, bg: str = WHITE, padx: int = 16, pady: int = 14) -> tk.Frame:
        frame = tk.Frame(parent, bg=bg, padx=padx, pady=pady, highlightbackground=BORDER, highlightthickness=1)
        if title:
            fg = WHITE if bg in (BLUE, DARK_CARD) else NAVY
            tk.Label(frame, text=title, bg=bg, fg=fg, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))
        return frame

    def _field(self, parent: tk.Frame, label: str, variable: tk.StringVar, widget: str = "entry", options=None):
        wrap = tk.Frame(parent, bg=WHITE)
        wrap.pack(fill="x", pady=4)
        tk.Label(wrap, text=label, bg=WHITE, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 2))
        if widget == "combo":
            control = ttk.Combobox(wrap, textvariable=variable, values=options or [], state="readonly")
        else:
            control = ttk.Entry(wrap, textvariable=variable)
        control.pack(fill="x")
        return control

    def _metric_card(self, parent: tk.Frame, title: str, value: str, accent: str = BLUE, note: str = "") -> tk.Frame:
        frame = tk.Frame(parent, bg=WHITE, padx=15, pady=12, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(frame, text=title, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(frame, text=value, bg=WHITE, fg=accent, font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(5, 2))
        tk.Label(frame, text=note, bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")
        return frame

    def _button(self, parent: tk.Frame, text: str, command, primary: bool = True) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=BLUE if primary else WHITE,
            fg=WHITE if primary else BLUE,
            activebackground=BLUE_DARK if primary else PALE_BLUE,
            activeforeground=WHITE if primary else BLUE,
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )

    def show_page(self, name: str) -> None:
        for frame in self.page_frames.values():
            frame.pack_forget()
        self.page_frames[name].pack(fill="both", expand=True)
        for nav_name, button in self.nav_buttons.items():
            if nav_name == name:
                button.configure(bg=BLUE, fg=WHITE)
            else:
                button.configure(bg=WHITE, fg=TEXT)
        self.recalculate(show_errors=False)

    def _bind_canvas_resizes(self) -> None:
        for canvas in (self.trend_canvas, self.donut_canvas, self.what_canvas):
            canvas.bind("<Configure>", self._schedule_canvas_redraw)

    def _schedule_canvas_redraw(self, _event=None) -> None:
        if self._resize_job is not None:
            self.root.after_cancel(self._resize_job)
        self._resize_job = self.root.after(80, self._redraw_all_charts)

    def _redraw_all_charts(self) -> None:
        self._resize_job = None
        if not self.current_results or not self.scenario_results:
            return
        self._draw_trend_chart(self.trend_points)
        self._draw_donut_chart(self.breakdown)
        self._draw_what_if_chart(self.current_results["profit"], self.scenario_results["profit"])

    # ==========================================================================
    # DASHBOARD
    # ==========================================================================
    def _build_dashboard(self) -> None:
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Dashboard"] = page

        self._page_heading(
            page,
            "Dashboard Overview",
            "Hello! Review business profitability, break-even status, expense shares, and trend projections.",
        )

        top_meta = tk.Frame(page, bg=BG)
        top_meta.pack(fill="x", pady=(0, 10))
        self.dash_name = tk.Label(top_meta, text="", bg=BG, fg=NAVY, font=("Segoe UI", 10, "bold"))
        self.dash_name.pack(side="left")

        ctrl = tk.Frame(top_meta, bg=BG)
        ctrl.pack(side="right")
        tk.Label(ctrl, text="Period:", bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left", padx=(0, 4))
        period_cb = ttk.Combobox(
            ctrl,
            textvariable=self.period_filter_var,
            values=["This Month", "Quarterly Trend", "Conservative"],
            state="readonly",
            width=16,
        )
        period_cb.pack(side="left", padx=(0, 10))
        period_cb.bind("<<ComboboxSelected>>", lambda _e: self.recalculate(show_errors=False))

        for mode, label in [("Standard", "Standard"), ("Stress", "Stress (+10%)")]:
            tk.Radiobutton(
                ctrl,
                text=label,
                variable=self.cost_mode_var,
                value=mode,
                bg=BG,
                fg=TEXT,
                activebackground=BG,
                command=lambda: self.recalculate(show_errors=False),
            ).pack(side="left", padx=2)

        metrics = tk.Frame(page, bg=BG)
        metrics.pack(fill="x")
        self.dash_metric_frames: list[tk.Frame] = []
        for idx, title in enumerate(["Total Revenue", "Total Expenses", "Net Profit / Loss", "Profit Margin"]):
            card = self._metric_card(metrics, title, "-", accent=BLUE if idx == 0 else TEXT)
            metrics.columnconfigure(idx, weight=1)
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            self.dash_metric_frames.append(card)

        mid = tk.Frame(page, bg=BG)
        mid.pack(fill="x", pady=(12, 0))
        mid.columnconfigure((0, 1), weight=1)

        status_card = self._card(mid, "Break-Even Status")
        status_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.dash_status_value = tk.Label(status_card, text="-", bg=WHITE, fg=BLUE, font=("Segoe UI", 14, "bold"))
        self.dash_status_value.pack(anchor="w")
        self.dash_be_value = tk.Label(status_card, text="Break-even: -", bg=WHITE, fg=MUTED, font=("Segoe UI", 9))
        self.dash_be_value.pack(anchor="w", pady=(4, 0))

        cm_card = self._card(mid, "Contribution Margin / Unit")
        cm_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self.dash_cm_value = tk.Label(cm_card, text="-", bg=WHITE, fg=BLUE, font=("Segoe UI", 18, "bold"))
        self.dash_cm_value.pack(anchor="w")

        charts = tk.Frame(page, bg=BG)
        charts.pack(fill="both", expand=True, pady=(12, 0))
        charts.columnconfigure(0, weight=2)
        charts.columnconfigure(1, weight=1)
        charts.rowconfigure(0, weight=1)

        trend_card = self._card(charts, "Revenue vs. Profit Trend")
        trend_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.trend_canvas = tk.Canvas(trend_card, bg=WHITE, highlightthickness=0, height=220)
        self.trend_canvas.pack(fill="both", expand=True)

        donut_card = self._card(charts, "Expense Breakdown")
        donut_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self.donut_canvas = tk.Canvas(donut_card, bg=WHITE, highlightthickness=0, height=220)
        self.donut_canvas.pack(fill="both", expand=True)

    # ==========================================================================
    # CALCULATOR
    # ==========================================================================
    def _build_calculator(self) -> None:
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Calculator"] = page

        self._page_heading(page, "Business Calculator", "Enter business figures to calculate profitability and break-even.")

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure((0, 1), weight=1)

        inputs = self._card(body, "Business & Product Inputs")
        inputs.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        preset_cb = self._field(
            inputs,
            "Preset Scenario",
            self.preset_var,
            widget="combo",
            options=["Printing Shop (P5 / P2)", "Mockup Benchmark (P100 / P50)"],
        )
        preset_cb.bind("<<ComboboxSelected>>", self.apply_preset)

        self._field(inputs, "Owner / Team name", self.owner_name_var)
        self._field(inputs, "Business name", self.business_name)
        self._field(inputs, "Product / service", self.product_name)
        self._field(
            inputs,
            "Business type",
            self.business_type_var,
            widget="combo",
            options=["Printing Shop", "Food Business", "Retail Store", "Other"],
        )

        period_box = tk.Frame(inputs, bg=WHITE)
        period_box.pack(fill="x", pady=4)
        tk.Label(period_box, text="Expense period", bg=WHITE, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        for period in ("Weekly", "Monthly"):
            tk.Radiobutton(
                period_box,
                text=period,
                variable=self.period_var,
                value=period,
                bg=WHITE,
                fg=TEXT,
                activebackground=WHITE,
                selectcolor=PALE_BLUE,
                font=("Segoe UI", 9),
            ).pack(side="left", padx=(0, 12))

        self._field(inputs, "Selling price per unit (P)", self.price_var)
        self._field(inputs, "Variable cost per unit (P)", self.var_cost_var)
        self._field(inputs, "Fixed expenses (P)", self.fixed_cost_var)
        self._field(inputs, "Expected sales quantity (units)", self.qty_var)

        share_row = tk.Frame(inputs, bg=WHITE)
        share_row.pack(fill="x", pady=(4, 0))
        for idx, (lbl, var) in enumerate(
            [("Rent %", self.rent_pct_var), ("Utilities %", self.utilities_pct_var), ("Others %", self.others_pct_var)]
        ):
            sub = tk.Frame(share_row, bg=WHITE)
            sub.pack(side="left", expand=True, fill="x", padx=(0 if idx == 0 else 6, 0))
            tk.Label(sub, text=lbl, bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
            ttk.Entry(sub, textvariable=var, width=8).pack(fill="x")

        actions = tk.Frame(inputs, bg=WHITE)
        actions.pack(fill="x", pady=(12, 0))
        self._button(actions, "Calculate Results", self.recalculate).pack(side="left")
        self._button(actions, "Clear Inputs", self.clear_inputs, primary=False).pack(side="left", padx=6)
        self._button(actions, "Reset Defaults", self.reset_defaults, primary=False).pack(side="left")

        results = self._card(body, "Automatic Results", bg=BLUE)
        results.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        self.calc_result_labels: dict[str, tk.Label] = {}
        rows = [
            ("revenue", "Total Revenue"),
            ("var_total", "Total Variable Cost"),
            ("fixed_cost", "Fixed Expenses"),
            ("total_exp", "Total Expenses"),
            ("profit", "Net Profit / Loss"),
            ("margin", "Profit Margin"),
            ("cm", "Contribution Margin / Unit"),
            ("bep_units", "Break-Even Quantity"),
        ]
        for key, label in rows:
            row = tk.Frame(results, bg=BLUE)
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label, bg=BLUE, fg="#EAF2FF", font=("Segoe UI", 10)).pack(side="left")
            val = tk.Label(row, text="-", bg=BLUE, fg=WHITE, font=("Segoe UI", 11, "bold"))
            val.pack(side="right")
            self.calc_result_labels[key] = val

        self.calc_status = tk.Label(
            results,
            text="Enter values and calculate.",
            bg="#DCEBFF",
            fg=BLUE_DARK,
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=10,
        )
        self.calc_status.pack(fill="x", pady=(16, 0))

    # ==========================================================================
    # WHAT-IF ANALYSIS
    # ==========================================================================
    def _build_what_if(self) -> None:
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["What-if Analysis"] = page

        self._page_heading(page, "What-if Analysis", "Compare your current setup against a proposed scenario.")

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)

        setup = self._card(body, "Proposed Scenario")
        setup.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._field(setup, "New selling price (P)", self.alt_price_var)
        self._field(setup, "New cost per unit (P)", self.alt_var_cost_var)
        self._field(setup, "Expected new sales (units)", self.alt_qty_var)
        self._button(setup, "Compare Scenarios", self.recalculate).pack(anchor="w", pady=(12, 0))

        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")

        top = tk.Frame(right, bg=BG)
        top.pack(fill="x")
        self.what_current_card = self._metric_card(top, "Current Setup Profit", "-")
        self.what_current_card.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.what_new_card = self._metric_card(top, "New Setup Profit", "-")
        self.what_new_card.pack(side="left", fill="both", expand=True, padx=(6, 0))

        diff_card = self._card(right, "Profit Difference", bg=PALE_BLUE)
        diff_card.pack(fill="x", pady=10)
        self.what_difference_value = tk.Label(diff_card, text="-", bg=PALE_BLUE, fg=BLUE, font=("Segoe UI", 20, "bold"))
        self.what_difference_value.pack(anchor="w")
        self.what_difference_note = tk.Label(diff_card, text="", bg=PALE_BLUE, fg=TEXT, font=("Segoe UI", 9))
        self.what_difference_note.pack(anchor="w")

        insight = self._card(right, "Analysis Insight", bg=DARK_CARD)
        insight.pack(fill="x", pady=(0, 10))
        self.what_insight_text = tk.Label(
            insight, text="", bg=DARK_CARD, fg=WHITE, justify="left", wraplength=540, font=("Segoe UI", 9)
        )
        self.what_insight_text.pack(anchor="w")

        be = tk.Frame(right, bg=BG)
        be.pack(fill="x")
        self.what_be_current = self._metric_card(be, "Current Break-Even", "-")
        self.what_be_current.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.what_be_new = self._metric_card(be, "New Break-Even", "-")
        self.what_be_new.pack(side="left", fill="both", expand=True, padx=(6, 0))

        chart_card = self._card(right, "Profit Comparison")
        chart_card.pack(fill="both", expand=True, pady=(10, 0))
        self.what_canvas = tk.Canvas(chart_card, bg=WHITE, highlightthickness=0, height=160)
        self.what_canvas.pack(fill="both", expand=True)

    # ==========================================================================
    # TARGET PROFIT PLANNER
    # ==========================================================================
    def _build_target(self) -> None:
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Target Planner"] = page

        self._page_heading(page, "Target Profit Planner", "Determine the sales volume required to hit a target profit.")

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure((0, 1), weight=1)

        goal = self._card(body, "Set Your Profit Goal")
        goal.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._field(goal, "Desired net profit (P)", self.target_profit_var)
        self.target_basis = tk.Label(goal, text="", bg=WHITE, fg=TEXT, justify="left", font=("Segoe UI", 10))
        self.target_basis.pack(anchor="w", pady=(12, 12))
        self._button(goal, "Calculate Target", self.recalculate).pack(anchor="w")

        result = self._card(body, "Your Target Results")
        result.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.target_units = tk.Label(result, text="- units", bg=WHITE, fg=BLUE, font=("Segoe UI", 24, "bold"))
        self.target_units.pack(anchor="w", pady=(0, 10))
        self.target_revenue = tk.Label(result, text="", bg=WHITE, fg=TEXT, font=("Segoe UI", 10))
        self.target_revenue.pack(anchor="w", pady=2)
        self.target_current = tk.Label(result, text="", bg=WHITE, fg=TEXT, font=("Segoe UI", 10))
        self.target_current.pack(anchor="w", pady=2)
        self.target_additional = tk.Label(result, text="", bg=WHITE, fg=TEXT, font=("Segoe UI", 10))
        self.target_additional.pack(anchor="w", pady=2)
        self.target_insight = tk.Label(
            result,
            text="",
            bg=DARK_CARD,
            fg=WHITE,
            padx=12,
            pady=12,
            justify="left",
            wraplength=420,
            font=("Segoe UI", 9),
        )
        self.target_insight.pack(fill="x", pady=(16, 0))

    # ==========================================================================
    # SUMMARY & EXPORT
    # ==========================================================================
    def _build_summary(self) -> None:
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Summary"] = page

        self._page_heading(page, "Business Summary", "Session overview across Calculator, What-if, and Target Planner.")

        cols = ("Module / Metric", "Current Set-up", "Proposed / Target", "Notes")
        self.summary_tree = ttk.Treeview(page, columns=cols, show="headings", height=11)
        for col in cols:
            self.summary_tree.heading(col, text=col)
            self.summary_tree.column(col, width=250, anchor="w")
        self.summary_tree.pack(fill="both", expand=True)

        bottom = tk.Frame(page, bg=BG)
        bottom.pack(fill="x", pady=(12, 0))
        self._button(bottom, "Download Business Summary (.txt)", self.export_report).pack(side="left")
        self.export_status = tk.Label(bottom, text="", bg=BG, fg=MUTED, font=("Segoe UI", 9))
        self.export_status.pack(side="left", padx=12)

    # --------------------------------------------------------------------------
    # ACTIONS, SYNC & CHARTS
    # --------------------------------------------------------------------------
    def apply_preset(self, _event=None) -> None:
        if "Mockup" in self.preset_var.get():
            self.business_name.set("Mockup Retail Sample")
            self.product_name.set("Standard Unit")
            self.price_var.set("100.00")
            self.var_cost_var.set("50.00")
            self.fixed_cost_var.set("10000.00")
            self.qty_var.set("500")
            self.alt_price_var.set("110.00")
            self.alt_var_cost_var.set("55.00")
            self.alt_qty_var.set("500")
            self.target_profit_var.set("30000.00")
        elif "Printing" in self.preset_var.get():
            self.business_name.set("Sample Printing Shop")
            self.product_name.set("Printed Page")
            self.price_var.set("5.00")
            self.var_cost_var.set("2.00")
            self.fixed_cost_var.set("3000.00")
            self.qty_var.set("2000")
            self.alt_price_var.set("5.50")
            self.alt_var_cost_var.set("2.00")
            self.alt_qty_var.set("2000")
            self.target_profit_var.set("5000.00")
        self.recalculate(show_errors=False)

    def clear_inputs(self) -> None:
        for var in (
            self.preset_var,
            self.owner_name_var,
            self.business_name,
            self.product_name,
            self.business_type_var,
            self.price_var,
            self.var_cost_var,
            self.fixed_cost_var,
            self.qty_var,
            self.rent_pct_var,
            self.utilities_pct_var,
            self.others_pct_var,
            self.alt_price_var,
            self.alt_var_cost_var,
            self.alt_qty_var,
            self.target_profit_var,
        ):
            var.set("")
        self.recalculate(show_errors=False)

    def reset_defaults(self) -> None:
        if not messagebox.askyesno("Reset Inputs", "Clear all fields so you can enter your own values?"):
            return
        self.period_var.set("Monthly")
        self.period_filter_var.set("This Month")
        self.cost_mode_var.set("Standard")
        self.clear_inputs()
        messagebox.showinfo("Cleared", "All input fields are now blank.")

    def recalculate(self, show_errors: bool = True) -> None:
        try:
            price = safe_number(self.price_var.get(), "Selling price")
            var_cost = safe_number(self.var_cost_var.get(), "Variable cost per unit")
            fixed = safe_number(self.fixed_cost_var.get(), "Fixed expenses")
            qty = safe_units(self.qty_var.get(), "Expected sales quantity")
            target = safe_number(self.target_profit_var.get(), "Desired net profit")

            alt_price = safe_number(self.alt_price_var.get(), "New selling price")
            alt_cost = safe_number(self.alt_var_cost_var.get(), "New cost per unit")
            alt_qty = safe_units(self.alt_qty_var.get(), "Expected new sales")

            rent_pct = safe_number(self.rent_pct_var.get(), "Rent share")
            util_pct = safe_number(self.utilities_pct_var.get(), "Utilities share")
            other_pct = safe_number(self.others_pct_var.get(), "Other share")
        except ValueError as err:
            if show_errors:
                messagebox.showerror("Invalid Input", str(err))
            return

        stress_factor = 1.10 if self.cost_mode_var.get() == "Stress" else 1.0
        eff_var_cost = var_cost * stress_factor
        eff_fixed_cost = fixed * stress_factor
        eff_alt_cost = alt_cost * stress_factor

        self.current_results = _compute_cvp(price, eff_var_cost, eff_fixed_cost, qty, target)
        self.scenario_results = _compute_cvp(alt_price, eff_alt_cost, eff_fixed_cost, alt_qty, target)
        self.current_inputs = {
            "owner": self.owner_name_var.get().strip(),
            "name": self.business_name.get().strip(),
            "product": self.product_name.get().strip(),
            "price": price,
            "var_cost": var_cost,
            "fixed": fixed,
            "qty": qty,
            "target": target,
            "alt_price": alt_price,
            "alt_cost": alt_cost,
            "alt_qty": alt_qty,
            "stress_factor": stress_factor,
        }

        # Meaningful list + loop for trend series
        multipliers = (
            [0.5, 0.65, 0.75, 0.85, 0.95]
            if self.period_filter_var.get() == "Conservative"
            else [0.6, 0.75, 0.9, 1.0, 1.15]
        )
        self.trend_points = []
        for m in multipliers:
            q_m = qty * m
            rev_m = calculate_revenue(price, q_m)
            exp_m = calculate_total_expenses(calculate_variable_cost(eff_var_cost, q_m), eff_fixed_cost)
            self.trend_points.append((rev_m, rev_m - exp_m))

        # Expense share list using effective fixed expenses
        self.breakdown = [
            ("Product Cost", self.current_results["var_total"]),
            ("Rent", eff_fixed_cost * (rent_pct / 100.0)),
            ("Utilities", eff_fixed_cost * (util_pct / 100.0)),
            ("Others", eff_fixed_cost * (other_pct / 100.0)),
        ]

        snapshot = f"{datetime.now().strftime('%H:%M:%S')} | {self.current_inputs['name'] or 'Business'} | Profit {money(self.current_results['profit'])}"
        if not self.scenario_history or self.scenario_history[-1] != snapshot:
            self.scenario_history.append(snapshot)

        self._refresh_dashboard()
        self._refresh_calculator()
        self._refresh_what_if()
        self._refresh_target()
        self._refresh_summary()

    @staticmethod
    def _set_card_value(card: tk.Frame, value: str, color: str) -> None:
        labels = [child for child in card.winfo_children() if isinstance(child, tk.Label)]
        if len(labels) >= 2:
            labels[1].configure(text=value, fg=color)

    def _refresh_dashboard(self) -> None:
        r = self.current_results
        inp = self.current_inputs
        if not r:
            return

        mode_tag = " [Stress +10%]" if inp["stress_factor"] > 1.0 else ""
        owner_part = f"Hello! {inp['owner']}" if inp["owner"] else "Hello!"
        biz_part = inp["name"] if inp["name"] else "Your Business"
        prod_part = f" ({inp['product']})" if inp["product"] else ""
        self.dash_name.configure(
            text=f"{owner_part} • {biz_part}{prod_part} • {self.period_var.get()}{mode_tag}"
        )

        cards_data = [
            (money_short(r["revenue"]), BLUE),
            (money_short(r["total_exp"]), TEXT),
            (money_short(r["profit"]), GREEN if r["profit"] >= 0 else RED),
            (f"{r['margin']:.1f}%", TEXT),
        ]
        for frame, (val, col) in zip(self.dash_metric_frames, cards_data):
            self._set_card_value(frame, val, col)

        self.dash_status_value.configure(text=r["status"], fg=GREEN if r["profit"] >= 0 else RED)
        be_txt = f"{r['bep_units']:,} units{mode_tag}" if r["bep_units"] is not None else "Not attainable (CM <= 0)"
        self.dash_be_value.configure(text=f"Break-even: {be_txt}")
        self.dash_cm_value.configure(text=money(r["cm"]))

        self._draw_trend_chart(self.trend_points)
        self._draw_donut_chart(self.breakdown)

    def _refresh_calculator(self) -> None:
        r = self.current_results
        if not r:
            return
        self.calc_result_labels["revenue"].configure(text=money(r["revenue"]))
        self.calc_result_labels["var_total"].configure(text=money(r["var_total"]))
        self.calc_result_labels["fixed_cost"].configure(text=money(r["fixed_cost"]))
        self.calc_result_labels["total_exp"].configure(text=money(r["total_exp"]))
        self.calc_result_labels["profit"].configure(text=money(r["profit"]))
        self.calc_result_labels["margin"].configure(text=f"{r['margin']:.2f}%")
        self.calc_result_labels["cm"].configure(text=money(r["cm"]))
        self.calc_result_labels["bep_units"].configure(
            text=f"{r['bep_units']:,} units" if r["bep_units"] is not None else "N/A"
        )
        self.calc_status.configure(
            text=r["status"],
            bg="#E4F5EB" if r["profit"] >= 0 else "#FCE8E6",
            fg=GREEN if r["profit"] >= 0 else RED,
        )

    def _refresh_what_if(self) -> None:
        cur = self.current_results
        prop = self.scenario_results
        inp = self.current_inputs
        if not cur or not prop:
            return
        diff = prop["profit"] - cur["profit"]
        self._set_card_value(self.what_current_card, money(cur["profit"]), GREEN if cur["profit"] >= 0 else RED)
        self._set_card_value(self.what_new_card, money(prop["profit"]), GREEN if prop["profit"] >= 0 else RED)

        sign = "+" if diff > 0 else ""
        self.what_difference_value.configure(text=f"{sign}{money(diff)}", fg=GREEN if diff >= 0 else RED)
        if diff > 0:
            note = "The proposed setup improves projected profit."
            insight = f"Proposed setup generates {money(diff)} more profit than current."
        elif diff < 0:
            note = "The proposed setup decreases projected profit."
            insight = f"Proposed setup generates {money(abs(diff))} less profit than current."
        else:
            note = "Both setups produce the same projected profit."
            insight = "No profit difference between current and proposed setups."

        mode_note = " (Stress +10% applied)" if inp["stress_factor"] > 1.0 else ""
        self.what_difference_note.configure(text=note)
        self.what_insight_text.configure(text=f"{insight}{mode_note}\nNote: Actual outcomes depend on demand.")

        cur_be = f"{cur['bep_units']:,} units" if cur["bep_units"] is not None else "N/A"
        new_be = f"{prop['bep_units']:,} units" if prop["bep_units"] is not None else "N/A"
        self._set_card_value(self.what_be_current, cur_be, BLUE)
        self._set_card_value(self.what_be_new, new_be, BLUE)
        self._draw_what_if_chart(cur["profit"], prop["profit"])

    def _refresh_target(self) -> None:
        r = self.current_results
        inp = self.current_inputs
        if not r or not inp:
            return

        self.target_basis.configure(
            text=(
                f"Selling price: {money(inp['price'])}\n"
                f"Unit cost: {money(inp['var_cost'])}\n"
                f"Fixed expenses: {money(inp['fixed'])}"
            )
        )
        req_units = r["target_units"]
        if req_units is None:
            self.target_units.configure(text="N/A")
            self.target_revenue.configure(text="Required revenue: N/A")
            self.target_current.configure(text=f"Current expected units: {inp['qty']:,}")
            self.target_additional.configure(text="Additional units needed: N/A")
            self.target_insight.configure(text="Selling price must exceed variable cost per unit to compute a target.")
            return

        add_units = max(0, req_units - inp["qty"])
        self.target_units.configure(text=f"{req_units:,} units")
        self.target_revenue.configure(text=f"Required revenue: {money(r['target_revenue'])}")
        self.target_current.configure(text=f"Current expected units: {inp['qty']:,} units")
        self.target_additional.configure(text=f"Additional units needed: {add_units:,} units")
        self.target_insight.configure(
            text=(
                f"To reach {money(inp['target'])} profit, sell {req_units:,} units "
                f"({add_units:,} additional units above current sales)."
            )
        )

    def _refresh_summary(self) -> None:
        cur = self.current_results
        prop = self.scenario_results
        inp = self.current_inputs
        if not cur or not prop:
            return

        for iid in self.summary_tree.get_children():
            self.summary_tree.delete(iid)

        diff = prop["profit"] - cur["profit"]
        req_units = cur["target_units"]
        add_units = max(0, req_units - inp["qty"]) if req_units is not None else None

        rows = [
            ("Revenue", money(cur["revenue"]), money(prop["revenue"]), f"{inp['qty']:,} units"),
            ("Total Expenses", money(cur["total_exp"]), money(prop["total_exp"]), self.cost_mode_var.get()),
            ("Net Profit / Loss", money(cur["profit"]), money(prop["profit"]), f"{'+' if diff > 0 else ''}{money(diff)}"),
            ("Profit Margin", f"{cur['margin']:.1f}%", f"{prop['margin']:.1f}%", cur["status"]),
            (
                "Break-Even Quantity",
                f"{cur['bep_units']:,}" if cur["bep_units"] is not None else "N/A",
                f"{prop['bep_units']:,}" if prop["bep_units"] is not None else "N/A",
                "Units required",
            ),
            (
                "Target Profit Plan",
                money(inp["target"]),
                f"{req_units:,} units" if req_units is not None else "N/A",
                f"+{add_units:,} needed" if add_units is not None else "N/A",
            ),
        ]
        for r in rows:
            self.summary_tree.insert("", "end", values=r)

    def _draw_trend_chart(self, points: list[tuple[float, float]]) -> None:
        c = self.trend_canvas
        c.delete("all")
        w, h = max(c.winfo_width(), 420), max(c.winfo_height(), 200)
        months = ["Jan", "Feb", "Mar", "Apr", "May"]
        max_v = max([max(r, p) for r, p in points] + [1.0]) if points else 1.0
        pad_l, pad_r, pad_t, pad_b = 48, 18, 22, 32
        plot_w = max(w - pad_l - pad_r, 60)
        plot_h = max(h - pad_t - pad_b, 40)

        c.create_line(pad_l, h - pad_b, w - pad_r, h - pad_b, fill=BORDER, width=2)
        rev_coords, prof_coords = [], []
        for i, (rev, prof) in enumerate(points):
            x = pad_l + (i / max(len(points) - 1, 1)) * plot_w
            y_rev = (h - pad_b) - (max(rev, 0.0) / max_v) * plot_h
            y_prof = (h - pad_b) - (max(prof, 0.0) / max_v) * plot_h
            rev_coords.extend([x, y_rev])
            prof_coords.extend([x, y_prof])
            c.create_text(x, h - pad_b + 14, text=months[i], fill=MUTED, font=("Segoe UI", 8))

        if len(rev_coords) >= 4:
            c.create_line(rev_coords, fill=BLUE, width=2.5)
            c.create_line(prof_coords, fill=GREEN, width=2)
        c.create_text(pad_l + 85, 12, text="Blue: Revenue  |  Green: Profit", fill=MUTED, font=("Segoe UI", 8, "bold"))

    def _draw_donut_chart(self, breakdown: list[tuple[str, float]]) -> None:
        c = self.donut_canvas
        c.delete("all")
        w, h = max(c.winfo_width(), 240), max(c.winfo_height(), 200)
        total = sum(max(v, 0.0) for _, v in breakdown)
        colors = [BLUE, "#60A5FA", NAVY, "#94A3B8"]
        cx, cy = w * 0.36, h * 0.54
        r = min(w, h) * 0.30

        if total <= 0:
            c.create_text(cx, cy, text="No expenses", fill=MUTED, font=("Segoe UI", 9))
            return

        start = 0.0
        for idx, (label, val) in enumerate(breakdown):
            extent = (max(val, 0.0) / total) * 360.0
            c.create_arc(cx - r, cy - r, cx + r, cy + r, start=start, extent=extent, fill=colors[idx % len(colors)], outline=WHITE)
            start += extent
            ly = 26 + idx * 24
            c.create_rectangle(w * 0.68, ly, w * 0.68 + 12, ly + 12, fill=colors[idx % len(colors)], outline="")
            c.create_text(w * 0.68 + 18, ly + 6, anchor="w", text=f"{label} ({val / total * 100:.0f}%)", fill=TEXT, font=("Segoe UI", 8))

        c.create_oval(cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55, fill=WHITE, outline="")

    def _draw_what_if_chart(self, current_profit: float, new_profit: float) -> None:
        c = self.what_canvas
        c.delete("all")
        w, h = max(c.winfo_width(), 360), max(c.winfo_height(), 150)
        vals = [("Current", current_profit), ("Proposed", new_profit)]
        max_abs = max(abs(current_profit), abs(new_profit), 1.0)
        baseline = h - 28
        slot = w / 2
        bar_w = min(78, slot * 0.35)

        c.create_line(24, baseline, w - 24, baseline, fill=BORDER, width=2)
        for i, (label, val) in enumerate(vals):
            x = slot * i + slot / 2
            bh = (abs(val) / max_abs) * max(h - 62, 10)
            y0 = baseline - bh if val >= 0 else baseline
            y1 = baseline if val >= 0 else baseline + bh
            color = GREEN if val >= 0 else RED
            c.create_rectangle(x - bar_w / 2, y0, x + bar_w / 2, y1, fill=color, outline="")
            c.create_text(x, max(12, y0 - 10), text=money_short(val), fill=TEXT, font=("Segoe UI", 9, "bold"))
            c.create_text(x, baseline + 14, text=label, fill=MUTED, font=("Segoe UI", 8))

    def export_report(self) -> None:
        if not self.current_results or not self.scenario_results:
            messagebox.showwarning("Empty Report", "Calculate results first before exporting.")
            return
        cur = self.current_results
        prop = self.scenario_results
        inp = self.current_inputs
        diff = prop["profit"] - cur["profit"]
        sign = "+" if diff > 0 else ""
        req_units = cur["target_units"]
        add_units = max(0, req_units - inp["qty"]) if req_units is not None else None

        lines = [
            "SMALL BUSINESS PROFITABILITY AND BREAK-EVEN ANALYSIS SYSTEM",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            f"Owner/Team: {inp['owner'] or 'N/A'} | Business: {inp['name'] or 'N/A'} | Product: {inp['product'] or 'N/A'}",
            f"Mode: {self.cost_mode_var.get()} | Period: {self.period_var.get()}",
            "",
            "[CURRENT SETUP]",
            f"Price: {money(inp['price'])} | Cost: {money(inp['var_cost'])} | Fixed: {money(inp['fixed'])} | Units: {inp['qty']:,}",
            f"Revenue: {money(cur['revenue'])} | Expenses: {money(cur['total_exp'])} | Profit: {money(cur['profit'])}",
            f"Margin: {cur['margin']:.2f}% | Contribution/Unit: {money(cur['cm'])} | Status: {cur['status']}",
            f"Break-Even: {cur['bep_units']:,} units" if cur["bep_units"] is not None else "Break-Even: N/A",
            "",
            "[WHAT-IF SCENARIO]",
            f"Proposed Profit: {money(prop['profit'])} | Difference: {sign}{money(diff)}",
            f"Proposed Break-Even: {prop['bep_units']:,} units" if prop["bep_units"] is not None else "Proposed Break-Even: N/A",
            "",
            "[TARGET PROFIT PLANNER]",
            f"Target Profit: {money(inp['target'])}",
            f"Required Units: {req_units:,}" if req_units is not None else "Required Units: N/A",
            f"Additional Units Needed: {add_units:,}" if add_units is not None else "Additional Units Needed: N/A",
        ]

        path = filedialog.asksaveasfilename(
            title="Save Business Summary",
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt")],
            initialfile="business_summary.txt",
        )
        if not path:
            return
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        self.export_status.configure(text=f"Saved to {path}", fg=GREEN)
        messagebox.showinfo("Report Saved", f"Your report was saved to:\n{path}")


def main() -> None:
    root = tk.Tk()
    ProfitabilityApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()