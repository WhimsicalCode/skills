// Acme Outfitters, a fictional shop: charging a card with Globex Pay, a fictional provider.
const GLOBEX_PAY = "https://api.globexpay.example/v1";

export class PaymentDeclined extends Error {}

export async function chargeCard(paymentMethodId, amount) {
  for (let attempt = 1; attempt <= 3; attempt++) {
    const response = await fetch(`${GLOBEX_PAY}/charges`, {
      method: "POST",
      headers: { Authorization: `Bearer ${process.env.GLOBEX_PAY_KEY}` },
      body: JSON.stringify({ paymentMethodId, amount }),
    });
    if (response.status === 402) {
      throw new PaymentDeclined();
    }
    if (response.ok) {
      return response.json();
    }
    await new Promise((resolve) => setTimeout(resolve, attempt * 500));
  }
  throw new Error("Globex Pay is unavailable");
}
