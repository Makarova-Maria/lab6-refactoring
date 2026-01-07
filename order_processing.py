# Константы
DEFAULT_CURRENCY = "USD"
TAX_RATE = 0.21
COUPON_SAVE10_RATE = 0.10
COUPON_SAVE20_RATE = 0.20
COUPON_SAVE20_SMALL_RATE = 0.05
COUPON_SAVE20_MIN_AMOUNT = 200
COUPON_VIP_DISCOUNT = 50
COUPON_VIP_SMALL_DISCOUNT = 10
COUPON_VIP_MIN_AMOUNT = 100


def parse_request(request: dict):
    user_id = request.get("user_id")
    items = request.get("items")
    coupon = request.get("coupon")
    currency = request.get("currency")
    return user_id, items, coupon, currency



def calculate_subtotal(items: list) -> int:
    """Рассчитывает общую сумму заказа."""
    subtotal = 0
    for item in items:
        subtotal += item["price"] * item["qty"]
    return subtotal

def validate_request(user_id, items, currency):
    """Проверяет корректность входных данных."""
    if user_id is None:
        raise ValueError("user_id is required")
    if items is None:
        raise ValueError("items is required")
    if currency is None:
        currency = DEFAULT_CURRENCY
    
    if type(items) is not list:
        raise ValueError("items must be a list")
    if len(items) == 0:
        raise ValueError("items must not be empty")
    
    for item in items:
        if "price" not in item or "qty" not in item:
            raise ValueError("item must have price and qty")
        if item["price"] <= 0:
            raise ValueError("price must be positive")
        if item["qty"] <= 0:
            raise ValueError("qty must be positive")
    
    return currency

def calculate_discount(subtotal: int, coupon: str) -> int:
    """Рассчитывает размер скидки по купону."""
    if coupon is None or coupon == "":
        return 0
    elif coupon == "SAVE10":
        return int(subtotal * COUPON_SAVE10_RATE)
    elif coupon == "SAVE20":
        if subtotal >= COUPON_SAVE20_MIN_AMOUNT:
            return int(subtotal * COUPON_SAVE20_RATE)
        else:
            return int(subtotal * COUPON_SAVE20_SMALL_RATE)
    elif coupon == "VIP":
        if subtotal < COUPON_VIP_MIN_AMOUNT:
            return COUPON_VIP_SMALL_DISCOUNT
        return COUPON_VIP_DISCOUNT
    else:
        raise ValueError("unknown coupon")




def calculate_tax(amount: int) -> int:
    """Рассчитывает налог."""
    return int(amount * TAX_RATE)   


def generate_order_id(user_id, items_count: int) -> str:
    """Генерирует ID заказа."""
    return f"{user_id}-{items_count}-X"


def process_checkout(request: dict) -> dict:
    user_id, items, coupon, currency = parse_request(request)

    currency = validate_request(user_id, items, currency)

    subtotal = calculate_subtotal(items)

    discount = calculate_discount(subtotal, coupon)

    total_after_discount = subtotal - discount
    if total_after_discount < 0:
        total_after_discount = 0

    tax = calculate_tax(total_after_discount)
    total = total_after_discount + tax

    order_id = generate_order_id(user_id, len(items))

    return {
        "order_id": order_id,
        "user_id": user_id,
        "currency": currency,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "items_count": len(items),
    }