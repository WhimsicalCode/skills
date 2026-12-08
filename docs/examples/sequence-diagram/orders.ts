// Acme Outfitters, a fictional shop: the route that places an order.
import { Router } from "express";
import { db } from "./db";
import { reserveStock, releaseStock } from "./inventory";
import { chargeCard, PaymentDeclined } from "./payments";
import { emailQueue } from "./queues";

export const orders = Router();

orders.post("/orders", async (req, res) => {
  const customer = await db.customers.findById(req.session.customerId);
  if (!customer) {
    return res.status(401).json({ error: "Sign in first" });
  }

  const cart = await db.carts.findOpen(customer.id);
  if (!cart || cart.items.length === 0) {
    return res.status(400).json({ error: "Your cart is empty" });
  }

  const reservation = await reserveStock(cart.items);
  if (!reservation.ok) {
    return res.status(409).json({ error: "Out of stock", items: reservation.missing });
  }

  let payment;
  try {
    payment = await chargeCard(customer.paymentMethodId, cart.total);
  } catch (err) {
    await releaseStock(reservation.id);
    if (err instanceof PaymentDeclined) {
      return res.status(402).json({ error: "Your card was declined" });
    }
    throw err;
  }

  const order = await db.orders.create({
    customerId: customer.id,
    cartId: cart.id,
    paymentId: payment.id,
  });

  await Promise.all([
    emailQueue.publish("order-confirmation", { orderId: order.id }),
    db.carts.close(cart.id),
  ]);

  res.status(201).json({ id: order.id });
});
