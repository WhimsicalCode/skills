"""Checkout for Acme's online shop: the demo for the code-to-flowchart skill.

`place_order` packs in what the skill draws: guard clauses that return or raise early, a loop
that skips and trims items, a `match` on the payment method, a retry loop around a payment
provider with errors handled differently, a call to another function (`price_order`, which can
be drawn as its own flowchart), and reads and writes to the database and the outside world.

Acme, its shop and its customers are fictional. The code is plain Python that parses, but it is
an example to draw, not to run: the database, payment provider and mailer are stand-ins.
"""

import logging
import time
from dataclasses import dataclass, field

log = logging.getLogger("acme.checkout")

MAX_ATTEMPTS = 3
FREE_SHIPPING_OVER = 50_00          # in cents
SHIPPING = 4_90


class EmptyCartError(Exception):
    pass


class UnsupportedPaymentError(Exception):
    pass


class CardDeclined(Exception):
    pass


class PaymentTimeout(Exception):
    pass


@dataclass
class OrderResult:
    status: str
    reason: str = ""
    order: object = None

    @classmethod
    def placed(cls, order):
        return cls("placed", order=order)

    @classmethod
    def rejected(cls, reason):
        return cls("rejected", reason)


@dataclass
class Order:
    customer: object
    lines: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    total: int = 0


def place_order(cart, customer, db, payments, mailer):
    """Turn a customer's cart into a paid order, or say why it can't be."""
    if not cart.items:
        raise EmptyCartError("Nothing to order")

    if customer.is_blocked:
        log.warning("Blocked customer %s tried to check out", customer.id)
        return OrderResult.rejected("account blocked")

    order = Order(customer)
    for item in cart.items:
        stock = db.stock_level(item.sku)
        if stock == 0:
            continue
        if stock < item.quantity:
            item.quantity = stock
            order.notes.append(f"Only {stock} of {item.sku} left")
        order.lines.append(item)

    if not order.lines:
        return OrderResult.rejected("everything is out of stock")

    order.total = price_order(order, customer)

    match customer.payment_method:
        case "card":
            charge = payments.card_charge
        case "invoice":
            if not customer.credit_approved:
                return OrderResult.rejected("invoice needs approved credit")
            charge = payments.invoice_charge
        case _:
            raise UnsupportedPaymentError(customer.payment_method)

    db.reserve_stock(order)
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            receipt = charge(customer, order.total)
            break
        except CardDeclined:
            db.release_stock(order)
            return OrderResult.rejected("card declined")
        except PaymentTimeout:
            if attempt == MAX_ATTEMPTS:
                db.release_stock(order)
                raise
            time.sleep(2 ** attempt)

    order.receipt = receipt
    db.save_order(order)
    mailer.send_confirmation(customer.email, order)
    return OrderResult.placed(order)


def price_order(order, customer):
    """The order's total in cents: its lines, less the customer's discount, plus shipping."""
    subtotal = sum(line.price * line.quantity for line in order.lines)
    if customer.loyalty_tier == "gold":
        subtotal = subtotal * 90 // 100
    elif customer.coupon and customer.coupon.is_valid():
        subtotal -= customer.coupon.amount
    if subtotal >= FREE_SHIPPING_OVER:
        return subtotal
    return subtotal + SHIPPING
