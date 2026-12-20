"""
Small Business Profitability and Break-Even Analysis System
Using Python 3 and Tkinter (standard library only).

Run: python app.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from math import ceil
from datetime import datetime


# ----------------------------- COLORS ---------------------------------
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


# -------------------------- CALCULATIONS -------------------------------
def calculate_business(price, unit_cost, fixed_costs, quantity):
    """Return the main profitability figures for one business setup."""
    revenue = price * quantity
    variable_total = unit_cost * quantity
    total_expenses = variable_total + fixed_costs
    profit = revenue - total_expenses
    margin = (profit / revenue * 100) if revenue > 0 else 0.0
    contribution = price - unit_cost

    if contribution > 0:
        break_even = ceil(fixed_costs / contribution)
    elif fixed_costs == 0 and contribution >= 0:
        break_even = 0
    else:
        break_even = None

    if profit > 0:
        status = "PROFITABLE"
    elif profit < 0:
        status = "OPERATING AT A LOSS"
    else:
        status = "AT BREAK-EVEN"

    return {
        "revenue": revenue,
        "variable_total": variable_total,
        "fixed_costs": fixed_costs,
        "total_expenses": total_expenses,
        "profit": profit,
        "margin": margin,
        "contribution": contribution,
        "break_even": break_even,
        "status": status,
    }


def calculate_target_sales(price, unit_cost, fixed_costs, target_profit):
    """Calculate the units and revenue required to reach a target profit."""
    contribution = price - unit_cost
    if contribution <= 0:
        return None
    units = ceil((fixed_costs + target_profit) / contribution)
    return {
        "units": units,
        "revenue": units * price,
        "additional_units": None,
    }


def money(value):
    """Format a number as Philippine pesos."""
    return f"₱{value:,.2f}"


def safe_number(value, label, allow_zero=True):
    """Validate numeric text and return a float or raise ValueError."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a valid number.")
    if number < 0 or (not allow_zero and number == 0):
        rule = "greater than zero" if not allow_zero else "zero or greater"
        raise ValueError(f"{label} must be {rule}.")
    return number


def safe_units(value, label):
    """Validate a whole-number sales quantity."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a whole number.")
    if number < 0 or not number.is_integer():
        raise ValueError(f"{label} must be a non-negative whole number.")
    return int(number)


# ----------------------------- APP ------------------------------------
class ProfitabilityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Small Business Profitability and Break-Even Analysis System")
        self.root.geometry("1180x760")
        self.root.minsize(980, 660)
        self.root.configure(bg=BG)

        # Shared business inputs
        self.business_name = tk.StringVar(value="Sample Printing Shop")
        self.product_name = tk.StringVar(value="Printed Page")
        self.business_type_var = tk.StringVar(value="Printing Shop")
        self.period_var = tk.StringVar(value="Monthly")
        self.price_var = tk.StringVar(value="5")
        self.unit_cost_var = tk.StringVar(value="2")
        self.fixed_var = tk.StringVar(value="3000")
        self.quantity_var = tk.StringVar(value="2000")
        self.target_var = tk.StringVar(value="5000")

        # Scenario inputs
        self.new_price_var = tk.StringVar(value="5.50")
        self.new_cost_var = tk.StringVar(value="2.00")
        self.new_quantity_var = tk.StringVar(value="2000")

        self.current_results = None
        self.scenario_results = None
        self.target_results = None
        self.page_frames = {}
        self.nav_buttons = {}

        self._setup_style()
        self._build_shell()
        self.show_page("Dashboard")
        self.refresh_all()

    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=6)
        style.configure("TEntry", padding=7)
        style.configure("TRadiobutton", background=WHITE, foreground=TEXT)
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", PALE_BLUE)],
                  foreground=[("selected", TEXT)])

    def _build_shell(self):
        # Top navigation header
        header = tk.Frame(self.root, bg=WHITE, height=76,
                          highlightbackground=BORDER, highlightthickness=1)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg=WHITE)
        brand.pack(side="left", padx=22)
        tk.Label(brand, text="◆", bg=WHITE, fg=BLUE,
                 font=("Segoe UI", 22, "bold")).pack(side="left", padx=(0, 8))
        tk.Label(brand, text="SMALL BUSINESS\nPROFITABILITY SYSTEM",
                 bg=WHITE, fg=NAVY, justify="left",
                 font=("Segoe UI", 10, "bold")).pack(side="left")

        nav = tk.Frame(header, bg=WHITE)
        nav.pack(side="right", padx=14)
        self.nav_names = [
            "Dashboard", "Calculator", "What-if Analysis",
            "Target Planner", "Summary"
        ]
        for name in self.nav_names:
            btn = tk.Button(
                nav, text=name, command=lambda n=name: self.show_page(n),
                relief="flat", bd=0, padx=12, pady=11,
                bg=WHITE, fg=TEXT, activebackground=PALE_BLUE,
                activeforeground=BLUE, font=("Segoe UI", 9, "bold"),
                cursor="hand2"
            )
            btn.pack(side="left", padx=2)
            self.nav_buttons[name] = btn

        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(fill="both", expand=True, padx=24, pady=20)

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=24, pady=(0, 10))
        tk.Label(
            footer,
            text="Academic project prototype • Results depend on the accuracy of user inputs",
            bg=BG, fg=MUTED, font=("Segoe UI", 8)
        ).pack(side="left")

        self._build_dashboard()
        self._build_calculator()
        self._build_what_if()
        self._build_target()
        self._build_summary()

    # -------------------------- UI HELPERS -----------------------------
    def _page_heading(self, parent, title, subtitle):
        tk.Label(parent, text=title, bg=BG, fg=NAVY,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 16))

    def _card(self, parent, title=None, bg=WHITE, padx=17, pady=15):
        frame = tk.Frame(parent, bg=bg, padx=padx, pady=pady,
                         highlightbackground=BORDER, highlightthickness=1)
        if title:
            tk.Label(frame, text=title, bg=bg, fg=NAVY,
                     font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 12))
        return frame

    def _field(self, parent, label, variable, width=22, widget="entry",
               options=None):
        wrap = tk.Frame(parent, bg=WHITE)
        wrap.pack(fill="x", pady=6)
        tk.Label(wrap, text=label, bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 4))
        if widget == "combo":
            control = ttk.Combobox(wrap, textvariable=variable,
                                   values=options or [], state="readonly",
                                   width=width)
        else:
            control = ttk.Entry(wrap, textvariable=variable, width=width)
        control.pack(fill="x")
        return control

    def _metric_card(self, parent, title, value, accent=BLUE, note=""):
        frame = tk.Frame(parent, bg=WHITE, padx=16, pady=14,
                         highlightbackground=BORDER, highlightthickness=1)
        tk.Label(frame, text=title, bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(frame, text=value, bg=WHITE, fg=accent,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(7, 2))
        if note:
            tk.Label(frame, text=note, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w")
        return frame

    def _button(self, parent, text, command, primary=True):
        return tk.Button(
            parent, text=text, command=command,
            bg=BLUE if primary else WHITE,
            fg=WHITE if primary else BLUE,
            activebackground=BLUE_DARK if primary else PALE_BLUE,
            activeforeground=WHITE if primary else BLUE,
            relief="flat", bd=0, padx=16, pady=9,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        )

    def _show_frame(self, name):
        for frame in self.page_frames.values():
            frame.pack_forget()
        self.page_frames[name].pack(fill="both", expand=True)

    def show_page(self, name):
        self._show_frame(name)
        for nav_name, button in self.nav_buttons.items():
            if nav_name == name:
                button.configure(bg=BLUE, fg=WHITE)
            else:
                button.configure(bg=WHITE, fg=TEXT)
        self.refresh_all()

    # -------------------------- DASHBOARD ------------------------------
    def _build_dashboard(self):
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Dashboard"] = page
        self._page_heading(page, "Dashboard Overview",
                           "Welcome! Review your business profitability based on your current inputs.")

        self.dash_name = tk.Label(page, text="", bg=BG, fg=MUTED,
                                  font=("Segoe UI", 10))
        self.dash_name.pack(anchor="w", pady=(0, 12))

        metrics = tk.Frame(page, bg=BG)
        metrics.pack(fill="x")
        self.dash_metric_frames = []
        for _ in range(4):
            metrics.columnconfigure(_, weight=1)
        for title in ["Total Revenue", "Total Expenses", "Net Profit / Loss", "Profit Margin"]:
            card = self._metric_card(metrics, title, "—")
            card.grid(row=0, column=len(self.dash_metric_frames), sticky="nsew",
                      padx=(0 if not self.dash_metric_frames else 9, 0), pady=2)
            self.dash_metric_frames.append(card)

        lower = tk.Frame(page, bg=BG)
        lower.pack(fill="both", expand=True, pady=(16, 0))
        lower.columnconfigure(0, weight=2)
        lower.columnconfigure(1, weight=1)

        self.dash_chart_card = self._card(lower, "Financial Overview")
        self.dash_chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
        self.dash_canvas = tk.Canvas(self.dash_chart_card, height=260,
                                     bg=WHITE, highlightthickness=0)
        self.dash_canvas.pack(fill="both", expand=True)

        side = tk.Frame(lower, bg=BG)
        side.grid(row=0, column=1, sticky="nsew")
        self.dash_status = self._card(side, "Break-Even Status")
        self.dash_status.pack(fill="x", pady=(0, 10))
        self.dash_status_value = tk.Label(self.dash_status, text="—",
                                          bg=WHITE, fg=BLUE,
                                          font=("Segoe UI", 15, "bold"),
                                          wraplength=230)
        self.dash_status_value.pack(anchor="w")
        self.dash_be_value = tk.Label(self.dash_status, text="Break-even: —",
                                      bg=WHITE, fg=MUTED,
                                      font=("Segoe UI", 9))
        self.dash_be_value.pack(anchor="w", pady=(7, 0))

        self.dash_contribution = self._card(side, "Contribution Margin / Unit")
        self.dash_contribution.pack(fill="x")
        self.dash_cm_value = tk.Label(self.dash_contribution, text="—",
                                      bg=WHITE, fg=BLUE,
                                      font=("Segoe UI", 20, "bold"))
        self.dash_cm_value.pack(anchor="w")

    def _draw_dashboard_chart(self):
        canvas = self.dash_canvas
        canvas.delete("all")
        if not self.current_results:
            return
        r = self.current_results
        values = [
            ("Revenue", r["revenue"], BLUE),
            ("Expenses", r["total_expenses"], "#75A7E8"),
            ("Profit / Loss", abs(r["profit"]), GREEN if r["profit"] >= 0 else RED),
        ]
        width = max(canvas.winfo_width(), 480)
        height = max(canvas.winfo_height(), 230)
        max_value = max([v[1] for v in values] + [1])
        chart_left, chart_right = 45, width - 20
        chart_top, chart_bottom = 20, height - 48
        canvas.create_line(chart_left, chart_bottom, chart_right, chart_bottom,
                           fill=BORDER, width=2)
        slot = (chart_right - chart_left) / len(values)
        bar_width = min(78, slot * 0.48)
        for index, (label, value, color) in enumerate(values):
            x = chart_left + slot * index + slot / 2
            bar_height = (value / max_value) * (chart_bottom - chart_top)
            y = chart_bottom - bar_height
            canvas.create_rectangle(x - bar_width / 2, y, x + bar_width / 2,
                                    chart_bottom, fill=color, outline="")
            canvas.create_text(x, max(chart_top + 8, y - 12),
                               text=f"₱{value:,.0f}", fill=TEXT,
                               font=("Segoe UI", 9, "bold"))
            canvas.create_text(x, chart_bottom + 20, text=label, fill=MUTED,
                               font=("Segoe UI", 8))

    # -------------------------- CALCULATOR -----------------------------
    def _build_calculator(self):
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Calculator"] = page
        self._page_heading(page, "Business Calculator",
                           "Enter your business figures to calculate profitability.")

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        inputs = self._card(body, "Business Information")
        inputs.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._field(inputs, "Business name", self.business_name)
        self._field(inputs, "Product / service", self.product_name)
        self._field(inputs, "Business type", self.business_type_var,
                    widget="combo", options=["Printing Shop", "Food Business", "Retail Store", "Other"])
        period_box = tk.Frame(inputs, bg=WHITE)
        period_box.pack(fill="x", pady=6)
        tk.Label(period_box, text="Expense period", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 4))
        for period in ["Weekly", "Monthly"]:
            tk.Radiobutton(period_box, text=period, variable=self.period_var,
                           value=period, bg=WHITE, fg=TEXT,
                           activebackground=WHITE, selectcolor=PALE_BLUE,
                           font=("Segoe UI", 9)).pack(side="left", padx=(0, 12))
        self._field(inputs, "Selling price per unit (₱)", self.price_var)
        self._field(inputs, "Variable cost per unit (₱)", self.unit_cost_var)
        self._field(inputs, "Fixed expenses (₱)", self.fixed_var)
        self._field(inputs, "Expected sales quantity (units)", self.quantity_var)

        actions = tk.Frame(inputs, bg=WHITE)
        actions.pack(fill="x", pady=(12, 0))
        self._button(actions, "Calculate Results", self.calculate_and_refresh).pack(side="left")
        self._button(actions, "Clear / Reset", self.reset_all, primary=False).pack(side="left", padx=8)

        results = self._card(body, "Automatic Results", bg=BLUE)
        results.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.calc_result_labels = {}
        for key, label in [
            ("revenue", "Total Revenue"),
            ("variable_total", "Total Product Cost"),
            ("fixed_costs", "Fixed Expenses"),
            ("total_expenses", "Total Expenses"),
            ("profit", "Net Profit / Loss"),
            ("margin", "Profit Margin"),
            ("break_even", "Break-Even Quantity"),
            ("contribution", "Contribution Margin / Unit"),
        ]:
            row = tk.Frame(results, bg=BLUE)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=label, bg=BLUE, fg="#EAF2FF",
                     font=("Segoe UI", 9)).pack(side="left")
            value = tk.Label(row, text="—", bg=BLUE, fg=WHITE,
                             font=("Segoe UI", 10, "bold"))
            value.pack(side="right")
            self.calc_result_labels[key] = value
        self.calc_status = tk.Label(results, text="Enter values and calculate.",
                                    bg="#DCEBFF", fg=BLUE_DARK,
                                    font=("Segoe UI", 10, "bold"), padx=10, pady=8)
        self.calc_status.pack(fill="x", pady=(14, 0))

    # -------------------------- WHAT-IF --------------------------------
    def _build_what_if(self):
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["What-if Analysis"] = page
        self._page_heading(page, "What-if Analysis",
                           "Experiment with different business decisions and compare projected outcomes.")

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)

        setup = self._card(body, "Proposed Scenario")
        setup.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(setup, text="Current setup values are taken from the Business Calculator.",
                 bg=WHITE, fg=MUTED, wraplength=270,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 8))
        self._field(setup, "New selling price (₱)", self.new_price_var)
        self._field(setup, "New cost per unit (₱)", self.new_cost_var)
        self._field(setup, "Expected new sales (units)", self.new_quantity_var)
        self._button(setup, "Compare Scenarios", self.calculate_and_refresh).pack(anchor="w", pady=(12, 0))

        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")
        top = tk.Frame(right, bg=BG)
        top.pack(fill="x")
        self.what_current_card = self._metric_card(top, "Current Setup Profit", "—")
        self.what_current_card.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.what_new_card = self._metric_card(top, "New Setup Profit", "—")
        self.what_new_card.pack(side="left", fill="both", expand=True, padx=(6, 0))

        self.what_difference = self._card(right, "Profit Difference", bg=PALE_BLUE)
        self.what_difference.pack(fill="x", pady=10)
        self.what_difference_value = tk.Label(self.what_difference, text="—",
                                              bg=PALE_BLUE, fg=BLUE,
                                              font=("Segoe UI", 21, "bold"))
        self.what_difference_value.pack(anchor="w")
        self.what_difference_note = tk.Label(self.what_difference, text="",
                                             bg=PALE_BLUE, fg=TEXT,
                                             font=("Segoe UI", 9))
        self.what_difference_note.pack(anchor="w", pady=(3, 0))

        self.what_insight = self._card(right, "Analysis Insight", bg=DARK_CARD)
        self.what_insight.pack(fill="x", pady=(0, 10))
        self.what_insight_text = tk.Label(self.what_insight, text="Enter valid values to compare scenarios.",
                                          bg=DARK_CARD, fg=WHITE,
                                          justify="left", wraplength=570,
                                          font=("Segoe UI", 9))
        self.what_insight_text.pack(anchor="w")

        be = tk.Frame(right, bg=BG)
        be.pack(fill="x")
        self.what_be_current = self._metric_card(be, "Current Break-Even", "—")
        self.what_be_current.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.what_be_new = self._metric_card(be, "New Break-Even", "—")
        self.what_be_new.pack(side="left", fill="both", expand=True, padx=(6, 0))

        chart_card = self._card(right, "Profit Comparison")
        chart_card.pack(fill="both", expand=True, pady=(10, 0))
        self.what_canvas = tk.Canvas(chart_card, height=150, bg=WHITE, highlightthickness=0)
        self.what_canvas.pack(fill="both", expand=True)

    def _draw_what_if_chart(self):
        canvas = self.what_canvas
        canvas.delete("all")
        if not self.current_results or not self.scenario_results:
            return
        current = self.current_results["profit"]
        proposed = self.scenario_results["profit"]
        values = [("Current", current), ("Proposed", proposed)]
        max_abs = max(abs(current), abs(proposed), 1)
        width = max(canvas.winfo_width(), 350)
        height = max(canvas.winfo_height(), 140)
        baseline = height - 28
        slot = width / 2
        bar_w = min(75, slot * .35)
        for i, (label, value) in enumerate(values):
            x = slot * i + slot / 2
            h = abs(value) / max_abs * (height - 65)
            y = baseline - h
            color = GREEN if value >= 0 else RED
            canvas.create_rectangle(x - bar_w / 2, y, x + bar_w / 2,
                                    baseline, fill=color, outline="")
            canvas.create_text(x, max(10, y - 10), text=money(value),
                               fill=TEXT, font=("Segoe UI", 9, "bold"))
            canvas.create_text(x, baseline + 14, text=label, fill=MUTED,
                               font=("Segoe UI", 8))

    # -------------------------- TARGET PLANNER -------------------------
    def _build_target(self):
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Target Planner"] = page
        self._page_heading(page, "Target Profit Planner",
                           "Find out how many units you need to sell to reach your desired profit.")

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        goal = self._card(body, "Set Your Profit Goal")
        goal.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._field(goal, "Desired net profit (₱)", self.target_var)
        tk.Label(goal, text="Based on your current Business Calculator inputs:",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(15, 8))
        self.target_basis = tk.Label(goal, text="", bg=WHITE, fg=TEXT,
                                     justify="left", font=("Segoe UI", 10),
)
        self.target_basis.pack(anchor="w")
        self._button(goal, "Calculate Target", self.calculate_and_refresh).pack(anchor="w", pady=(18, 0))

        result = self._card(body, "Your Target Results")
        result.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self.target_units = tk.Label(result, text="— units", bg=WHITE, fg=BLUE,
                                     font=("Segoe UI", 25, "bold"))
        self.target_units.pack(anchor="w", pady=(4, 12))
        self.target_revenue = tk.Label(result, text="Required revenue: —",
                                       bg=WHITE, fg=TEXT, font=("Segoe UI", 10))
        self.target_revenue.pack(anchor="w", pady=4)
        self.target_current = tk.Label(result, text="Current expected units: —",
                                       bg=WHITE, fg=TEXT, font=("Segoe UI", 10))
        self.target_current.pack(anchor="w", pady=4)
        self.target_additional = tk.Label(result, text="Additional units needed: —",
                                          bg=WHITE, fg=TEXT, font=("Segoe UI", 10))
        self.target_additional.pack(anchor="w", pady=4)
        self.target_insight = tk.Label(result, text="",
                                       bg=DARK_CARD, fg=WHITE, padx=12, pady=12,
                                       justify="left", wraplength=400,
                                       font=("Segoe UI", 9))
        self.target_insight.pack(fill="x", pady=(18, 0))

    # -------------------------- SUMMARY --------------------------------
    def _build_summary(self):
        page = tk.Frame(self.content, bg=BG)
        self.page_frames["Summary"] = page
        self._page_heading(page, "Business Summary",
                           "Overview of your current session calculations.")

        cards = tk.Frame(page, bg=BG)
        cards.pack(fill="x")
        for i in range(3):
            cards.columnconfigure(i, weight=1)
        self.summary_boxes = []
        for i, title in enumerate(["Calculator Summary", "What-if Analysis Summary",
                                   "Target Profit Summary"]):
            box = self._card(cards, title)
            box.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            label = tk.Label(box, text="No results yet.", bg=WHITE, fg=TEXT,
                             justify="left", anchor="nw",
                             font=("Segoe UI", 9), wraplength=260)
            label.pack(fill="both", expand=True, anchor="w")
            self.summary_boxes.append(label)

        export = self._card(page, "Export Report")
        export.pack(anchor="e", pady=18)
        tk.Label(export, text="Save the current calculations as a text report.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
        self._button(export, "Download Business Summary", self.export_report).pack(anchor="w")

    # ----------------------- INPUT / REFRESH ---------------------------
    def read_current_inputs(self):
        name = self.business_name.get().strip() or "Unnamed Business"
        product = self.product_name.get().strip() or "Product / Service"
        price = safe_number(self.price_var.get(), "Selling price")
        unit_cost = safe_number(self.unit_cost_var.get(), "Variable cost per unit")
        fixed = safe_number(self.fixed_var.get(), "Fixed expenses")
        quantity = safe_units(self.quantity_var.get(), "Expected sales quantity")
        if price <= unit_cost:
            # A price not above unit cost is allowed for loss analysis, but break-even
            # and target-profit calculations will be reported as unavailable.
            pass
        return name, product, price, unit_cost, fixed, quantity

    def calculate_and_refresh(self):
        try:
            name, product, price, unit_cost, fixed, quantity = self.read_current_inputs()
            target_profit = safe_number(self.target_var.get(), "Desired net profit")
            new_price = safe_number(self.new_price_var.get(), "New selling price")
            new_cost = safe_number(self.new_cost_var.get(), "New cost per unit")
            new_quantity = safe_units(self.new_quantity_var.get(), "Expected new sales")
        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))
            return

        self.current_results = calculate_business(price, unit_cost, fixed, quantity)
        self.scenario_results = calculate_business(new_price, new_cost, fixed, new_quantity)
        self.target_results = calculate_target_sales(price, unit_cost, fixed, target_profit)
        self.current_name = name
        self.current_product = product
        self.current_inputs = {
            "price": price, "unit_cost": unit_cost, "fixed": fixed,
            "quantity": quantity, "target_profit": target_profit,
            "new_price": new_price, "new_cost": new_cost,
            "new_quantity": new_quantity,
        }
        self.refresh_all()

    def refresh_all(self):
        # Calculate with the current valid values; avoid interrupting page navigation.
        try:
            name, product, price, unit_cost, fixed, quantity = self.read_current_inputs()
            target_profit = safe_number(self.target_var.get(), "Desired net profit")
            new_price = safe_number(self.new_price_var.get(), "New selling price")
            new_cost = safe_number(self.new_cost_var.get(), "New cost per unit")
            new_quantity = safe_units(self.new_quantity_var.get(), "Expected new sales")
        except ValueError:
            return

        self.current_results = calculate_business(price, unit_cost, fixed, quantity)
        self.scenario_results = calculate_business(new_price, new_cost, fixed, new_quantity)
        self.target_results = calculate_target_sales(price, unit_cost, fixed, target_profit)
        self.current_name = name
        self.current_product = product
        self.current_inputs = {
            "price": price, "unit_cost": unit_cost, "fixed": fixed,
            "quantity": quantity, "target_profit": target_profit,
            "new_price": new_price, "new_cost": new_cost,
            "new_quantity": new_quantity,
        }
        self._refresh_dashboard()
        self._refresh_calculator()
        self._refresh_what_if()
        self._refresh_target()
        self._refresh_summary()

    def _refresh_dashboard(self):
        r = self.current_results
        if not r:
            return
        self.dash_name.configure(text=f"{self.current_name}  •  {self.current_product}")
        vals = [
            (money(r["revenue"]), BLUE),
            (money(r["total_expenses"]), TEXT),
            (money(r["profit"]), GREEN if r["profit"] >= 0 else RED),
            (f'{r["margin"]:.1f}%', TEXT),
        ]
        for frame, (value, color) in zip(self.dash_metric_frames, vals):
            # Update the metric value label already inside each card.
            labels = [child for child in frame.winfo_children()
                      if isinstance(child, tk.Label)]
            if len(labels) > 1:
                labels[1].configure(text=value, fg=color)
        self.dash_status_value.configure(text=r["status"])
        be_text = f'{r["break_even"]:,} units' if r["break_even"] is not None else "Not attainable with current contribution margin"
        self.dash_be_value.configure(text=f"Break-even: {be_text}")
        self.dash_cm_value.configure(text=money(r["contribution"]))
        self._draw_dashboard_chart()

    def _refresh_calculator(self):
        r = self.current_results
        if not r:
            return
        values = {
            "revenue": money(r["revenue"]),
            "variable_total": money(r["variable_total"]),
            "fixed_costs": money(r["fixed_costs"]),
            "total_expenses": money(r["total_expenses"]),
            "profit": money(r["profit"]),
            "margin": f'{r["margin"]:.2f}%',
            "break_even": f'{r["break_even"]:,} units' if r["break_even"] is not None else "N/A",
            "contribution": money(r["contribution"]),
        }
        for key, value in values.items():
            self.calc_result_labels[key].configure(text=value)
        self.calc_status.configure(
            text=r["status"],
            bg="#E4F5EB" if r["profit"] >= 0 else "#FCE8E6",
            fg=GREEN if r["profit"] >= 0 else RED
        )

    def _refresh_what_if(self):
        current = self.current_results
        proposed = self.scenario_results
        if not current or not proposed:
            return
        difference = proposed["profit"] - current["profit"]
        self._set_metric_value(self.what_current_card, money(current["profit"]),
                               GREEN if current["profit"] >= 0 else RED)
        self._set_metric_value(self.what_new_card, money(proposed["profit"]),
                               GREEN if proposed["profit"] >= 0 else RED)
        self.what_difference_value.configure(
            text=("+" if difference > 0 else "") + money(difference),
            fg=GREEN if difference >= 0 else RED
        )
        if difference > 0:
            description = "The proposed setup improves projected profit."
            insight = (f"Based on the entered inputs, the proposed setup produces "
                       f"{money(difference)} more profit than the current setup.")
        elif difference < 0:
            description = "The proposed setup decreases projected profit."
            insight = (f"The proposed setup produces {money(abs(difference))} "
                       f"less profit than the current setup.")
        else:
            description = "Both setups have the same projected profit."
            insight = "Both setups produce the same projected profit."
        self.what_difference_note.configure(text=description)
        self.what_insight_text.configure(
            text=insight + "\n\nNote: Actual profit may vary depending on customer demand and actual sales."
        )
        self._set_metric_value(self.what_be_current,
                               f'{current["break_even"]:,} units' if current["break_even"] is not None else "N/A")
        self._set_metric_value(self.what_be_new,
                               f'{proposed["break_even"]:,} units' if proposed["break_even"] is not None else "N/A")
        self._draw_what_if_chart()

    def _set_metric_value(self, card, value, color=BLUE):
        labels = [child for child in card.winfo_children()
                  if isinstance(child, tk.Label)]
        if len(labels) > 1:
            labels[1].configure(text=value, fg=color)

    def _refresh_target(self):
        target = self.target_results
        values = self.current_inputs
        self.target_basis.configure(
            text=(f'Selling price: {money(values["price"])}\n'
                  f'Unit cost: {money(values["unit_cost"])}\n'
                  f'Fixed expenses: {money(values["fixed"])}')
        )
        if target is None:
            self.target_units.configure(text="N/A")
            self.target_revenue.configure(text="Required revenue: N/A")
            self.target_current.configure(text=f'Current expected units: {values["quantity"]:,}')
            self.target_additional.configure(text="Additional units needed: N/A")
            self.target_insight.configure(
                text="A target profit cannot be calculated because the selling price must be higher than the variable cost per unit."
            )
        else:
            additional = max(0, target["units"] - values["quantity"])
            self.target_units.configure(text=f'{target["units"]:,} units')
            self.target_revenue.configure(text=f'Required revenue: {money(target["revenue"])}')
            self.target_current.configure(text=f'Current expected units: {values["quantity"]:,} units')
            self.target_additional.configure(text=f'Additional units needed: {additional:,} units')
            self.target_insight.configure(
                text=(f'To reach a target profit of {money(values["target_profit"])}, '
                      f'you need to sell {target["units"]:,} units. '
                      f'That is {additional:,} more units than your current estimate.'
                      if additional > 0 else
                      f'Your current expected sales already meet or exceed the required '
                      f'{target["units"]:,} units for the target profit.')
            )

    def _refresh_summary(self):
        r = self.current_results
        s = self.scenario_results
        t = self.target_results
        v = self.current_inputs
        if not r or not s:
            return
        self.summary_boxes[0].configure(
            text=(f'Business: {self.current_name}\n'
                  f'Selling Price: {money(v["price"])}\n'
                  f'Unit Cost: {money(v["unit_cost"])}\n'
                  f'Fixed Expenses: {money(v["fixed"])}\n'
                  f'Expected Sales: {v["quantity"]:,} units\n\n'
                  f'Projected Net Profit: {money(r["profit"])}')
        )
        self.summary_boxes[1].configure(
            text=(f'Current Setup Profit: {money(r["profit"])}\n'
                  f'Proposed Setup Profit: {money(s["profit"])}\n'
                  f'Profit Difference: {money(s["profit"] - r["profit"])}\n'
                  f'Current Break-Even: {r["break_even"] if r["break_even"] is not None else "N/A"}\n'
                  f'Proposed Break-Even: {s["break_even"] if s["break_even"] is not None else "N/A"}')
        )
        self.summary_boxes[2].configure(
            text=(f'Desired Net Profit: {money(v["target_profit"])}\n'
                  f'Required Sales Quantity: {t["units"]:,} units\n'
                  f'Required Revenue: {money(t["revenue"])}'
                  if t else
                  f'Desired Net Profit: {money(v["target_profit"])}\n'
                  'Required Sales Quantity: N/A\n'
                  'Selling price must exceed unit cost.')
        )

    # -------------------------- RESET / EXPORT -------------------------
    def reset_all(self):
        if not messagebox.askyesno("Reset Inputs", "Restore all fields to the sample printing shop values?"):
            return
        self.business_name.set("Sample Printing Shop")
        self.product_name.set("Printed Page")
        self.business_type_var.set("Printing Shop")
        self.period_var.set("Monthly")
        self.price_var.set("5")
        self.unit_cost_var.set("2")
        self.fixed_var.set("3000")
        self.quantity_var.set("2000")
        self.target_var.set("5000")
        self.new_price_var.set("5.50")
        self.new_cost_var.set("2.00")
        self.new_quantity_var.set("2000")
        self.refresh_all()
        messagebox.showinfo("Reset Complete", "All inputs have been restored to the sample values.")

    def export_report(self):
        try:
            self.calculate_and_refresh()
            if not self.current_results:
                return
        except Exception:
            return
        r = self.current_results
        s = self.scenario_results
        t = self.target_results
        v = self.current_inputs
        difference = s["profit"] - r["profit"]
        report_lines = [
            "SMALL BUSINESS PROFITABILITY AND BREAK-EVEN ANALYSIS SYSTEM",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
            f"Business: {self.current_name}",
            f"Business type: {self.business_type_var.get()}",
            f"Expense period: {self.period_var.get()}",
            f"Product / Service: {self.current_product}",
            "",
            "CURRENT BUSINESS CALCULATIONS",
            f"Selling price per unit: {money(v['price'])}",
            f"Variable cost per unit: {money(v['unit_cost'])}",
            f"Fixed expenses: {money(v['fixed'])}",
            f"Expected sales: {v['quantity']:,} units",
            f"Total revenue: {money(r['revenue'])}",
            f"Total variable cost: {money(r['variable_total'])}",
            f"Total expenses: {money(r['total_expenses'])}",
            f"Net profit / loss: {money(r['profit'])}",
            f"Profit margin: {r['margin']:.2f}%",
            f"Contribution margin per unit: {money(r['contribution'])}",
            f"Break-even quantity: {r['break_even'] if r['break_even'] is not None else 'N/A'}",
            "",
            "WHAT-IF ANALYSIS",
            f"Current setup profit: {money(r['profit'])}",
            f"Proposed setup profit: {money(s['profit'])}",
            f"Profit difference: {money(difference)}",
            f"New selling price: {money(v['new_price'])}",
            f"New cost per unit: {money(v['new_cost'])}",
            f"Expected new sales: {v['new_quantity']:,} units",
            f"Current break-even: {r['break_even'] if r['break_even'] is not None else 'N/A'}",
            f"Proposed break-even: {s['break_even'] if s['break_even'] is not None else 'N/A'}",
            "",
            "TARGET PROFIT PLANNER",
            f"Desired net profit: {money(v['target_profit'])}",
            f"Required units: {t['units'] if t else 'N/A'}",
            f"Required revenue: {money(t['revenue']) if t else 'N/A'}",
            "",
            "Note: Results are based on user-provided assumptions and are not guaranteed actual outcomes."
        ]
        path = filedialog.asksaveasfilename(
            title="Save Business Summary",
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt")],
            initialfile="business_summary.txt"
        )
        if not path:
            return
        with open(path, "w", encoding="utf-8") as file:
            file.write("\n".join(report_lines))
        messagebox.showinfo("Report Saved", f"Your report was saved to:\n{path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ProfitabilityApp(root)
    root.mainloop()
