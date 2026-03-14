# ============================================================
# Program: Purchase Summary with Discounts
# ============================================================

SEPARATOR = "=" * 40

# --- DISCOUNT RULES (single source of truth) ---
VIP_DISCOUNT_PCT: int = 20
TIER_DISCOUNTS: list[tuple[float, int]] = [
    (500.0, 10),  # gross_total >= 500 → 10%
    (200.0, 5),   # gross_total >= 200 →  5%
    (0.0, 0),     # otherwise         →  0%
]


# ------------------------------------------------------------------ #
#  Pure business-logic functions (no I/O, easy to unit-test)          #
# ------------------------------------------------------------------ #

def calculate_gross_total(quantity: int, unit_price: float) -> float:
    """Return quantity × unit_price.

    Guard clauses:
        - quantity must be >= 1
        - unit_price must be > 0
    """
    if quantity < 1:
        raise ValueError(f"Quantity must be at least 1, got {quantity}.")
    if unit_price <= 0:
        raise ValueError(f"Unit price must be greater than 0, got {unit_price}.")
    return quantity * unit_price


def get_discount_percentage(gross_total: float, is_vip: bool) -> int:
    """Return the discount percentage to apply (0–100).

    Guard clause:
        - gross_total must be >= 0
    """
    if gross_total < 0:
        raise ValueError(f"Gross total cannot be negative, got {gross_total}.")

    if is_vip:
        return VIP_DISCOUNT_PCT

    # Walk the tier table; first matching threshold wins (DRY)
    for threshold, percentage in TIER_DISCOUNTS:
        if gross_total >= threshold:
            return percentage

    return 0  # fallback (should never be reached with the current table)


def calculate_discount_amount(gross_total: float, discount_pct: int) -> float:
    """Return the monetary discount for a given percentage.

    Guard clauses:
        - gross_total must be >= 0
        - discount_pct must be between 0 and 100 inclusive
    """
    if gross_total < 0:
        raise ValueError(f"Gross total cannot be negative, got {gross_total}.")
    if not (0 <= discount_pct <= 100):
        raise ValueError(f"Discount percentage must be 0–100, got {discount_pct}.")
    return gross_total * (discount_pct / 100)


def calculate_net_total(gross_total: float, discount_amount: float) -> float:
    """Return gross_total minus discount_amount.

    Guard clauses:
        - gross_total must be >= 0
        - discount_amount must not exceed gross_total
    """
    if gross_total < 0:
        raise ValueError(f"Gross total cannot be negative, got {gross_total}.")
    if discount_amount > gross_total:
        raise ValueError(
            f"Discount amount ({discount_amount}) cannot exceed "
            f"gross total ({gross_total})."
        )
    return gross_total - discount_amount


def format_summary(
    customer_name: str,
    gross_total: float,
    discount_amount: float,
    discount_pct: int,
    net_total: float,
) -> str:
    """Return a formatted purchase-summary string.

    Guard clause:
        - customer_name must not be empty
    """
    if not customer_name or not customer_name.strip():
        raise ValueError("Customer name must not be empty.")

    lines = [
        "",
        SEPARATOR,
        f"Purchase Summary — Customer: {customer_name.strip()}",
        SEPARATOR,
        f"Gross Value:        € {gross_total:.2f}",
        f"Discount Applied:   € {discount_amount:.2f}  ({discount_pct}%)",
        f"Amount Due:         € {net_total:.2f}",
        SEPARATOR,
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ #
#  I/O layer — thin orchestrator                                       #
# ------------------------------------------------------------------ #

def get_validated_input(prompt: str, cast, validator=None):
    """Generic input helper: prompts, casts, and optionally validates.

    Args:
        prompt:    Text shown to the user.
        cast:      Callable to convert the raw string (e.g. int, float, str).
        validator: Optional callable(value) -> bool; raises ValueError if False.

    Returns:
        The validated, cast value.
    """
    while True:
        try:
            raw = input(prompt)
            value = cast(raw)
            if validator and not validator(value):
                raise ValueError
            return value
        except ValueError:
            print("  ✗ Invalid input. Please try again.")


def main() -> None:
    """Entry point: collect inputs, call business-logic, print result."""
    customer_name = get_validated_input(
        "Customer name: ",
        str,
        lambda v: bool(v.strip()),
    )
    quantity = get_validated_input(
        "Quantity of items: ",
        int,
        lambda v: v >= 1,
    )
    unit_price = get_validated_input(
        "Unit price (€): ",
        float,
        lambda v: v > 0,
    )
    vip_answer = get_validated_input(
        "Is the customer VIP? (yes/no): ",
        str,
        lambda v: v.strip().lower() in {"yes", "no"},
    )
    is_vip = vip_answer.strip().lower() == "yes"

    # Business logic
    gross_total = calculate_gross_total(quantity, unit_price)
    discount_pct = get_discount_percentage(gross_total, is_vip)
    discount_amount = calculate_discount_amount(gross_total, discount_pct)
    net_total = calculate_net_total(gross_total, discount_amount)

    # Output
    print(format_summary(customer_name, gross_total, discount_amount, discount_pct, net_total))


if __name__ == "__main__":
    main()
