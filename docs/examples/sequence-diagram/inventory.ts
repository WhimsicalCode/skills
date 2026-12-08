// Acme Outfitters, a fictional shop: holding stock for a cart while it's paid for.
import { db } from "./db";

export async function reserveStock(items) {
  return db.transaction(async (tx) => {
    const missing = [];
    for (const item of items) {
      const stock = await tx.stock.lockRow(item.sku);
      if (stock.available < item.quantity) {
        missing.push(item.sku);
      }
    }
    if (missing.length > 0) {
      return { ok: false, missing };
    }
    const id = await tx.reservations.create(items);
    return { ok: true, id };
  });
}

export async function releaseStock(reservationId) {
  await db.reservations.delete(reservationId);
}
