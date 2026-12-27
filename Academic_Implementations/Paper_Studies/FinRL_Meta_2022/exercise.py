"""A one-asset integer-order exercise with inventory and cash constraints."""


def execute(cash, holdings, request, price, cap, fee_per_share=0):
    values = (cash, holdings, request, price, cap, fee_per_share)
    if any(type(v) is not int for v in values):
        raise ValueError("Use integer cents and integer share counts")
    if cash < 0 or holdings < 0 or price <= 0 or cap < 0 or not 0 <= fee_per_share < price:
        raise ValueError("Invalid starting balance or trading settings")
    if request >= 0:
        filled = min(request, cap, cash // (price + fee_per_share))
    else:
        filled = -min(-request, cap, holdings)
    new_cash = cash - filled * price - abs(filled) * fee_per_share
    return new_cash, holdings + filled, filled


if __name__ == "__main__":
    cash, shares = 2500, 2
    for units in (20, 20, -20):
        cash, shares, filled = execute(cash, shares, units, 500, 10, 5)
        print(f"Request {units:+d}; fill {filled:+d}; cash {cash}; shares {shares}")
