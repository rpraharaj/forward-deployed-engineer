def refund(payment, amount):
    if not 0 < amount <= payment["paid_minor"]:
        raise ValueError("invalid amount")
    return payment["id"], amount, "USD"


def export_row(record):
    payment_id, amount, currency = record
    if currency != "USD":
        raise ValueError("USD settlement only")
    return f"{payment_id},{amount}"


if __name__ == "__main__":
    for code in ("USD", "EUR"):
        payment = {"id": 7, "currency": code, "paid_minor": 2000}
        try:
            result = refund(payment, 500)
            print(code, result, export_row(result))
        except ValueError as error:
            print(code, error)
