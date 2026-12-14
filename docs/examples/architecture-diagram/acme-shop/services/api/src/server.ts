// The Orders API: places orders, charges them with Globex Pay, and queues them for fulfilment.
import express from "express";
import { rateLimit } from "express-rate-limit";
import { Pool } from "pg";
import Redis from "ioredis";
import { SQSClient, SendMessageCommand } from "@aws-sdk/client-sqs";

const db = new Pool({ connectionString: process.env.DATABASE_URL });
const sessions = new Redis(process.env.REDIS_URL!);
const queue = new SQSClient({});
const app = express();
app.use(rateLimit({ windowMs: 60_000, limit: 100 }));

app.post("/api/orders", async (req, res) => {
  const customerId = await sessions.get(`session:${req.headers.cookie}`);
  const order = await db.query("insert into orders (customer_id) values ($1) returning id", [customerId]);
  await fetch(`${process.env.GLOBEX_PAY_URL}/v1/charges`, {
    method: "POST",
    headers: { Authorization: `Bearer ${process.env.GLOBEX_PAY_KEY}` },
    body: JSON.stringify({ order: order.rows[0].id }),
  });
  await queue.send(new SendMessageCommand({
    QueueUrl: process.env.ORDERS_QUEUE_URL,
    MessageBody: JSON.stringify({ orderId: order.rows[0].id }),
  }));
  res.status(201).json(order.rows[0]);
});

app.listen(4000);
