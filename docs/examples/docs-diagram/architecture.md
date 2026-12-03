# Acme Shop: how an order is placed

Acme Shop is a fictional online shop. This page explains what happens between a customer
clicking **Place order** and the parcel leaving the warehouse.

```text
  customer                                   +-------------------+
  places an order  ---->  Orders API  ---->  |  in stock?        |
                                             +-------------------+
                                               | yes          | no
                                               v              v
                                         orders DB      back-order email
                                               |
                                               v
                                       fulfilment worker  ---->  carrier  ---->  shipped
                                               |
                                               v
                                       "on its way" email
```

The Orders API checks the stock for every item in the cart. If something is missing, the
customer gets a back-order email and nothing is charged. Otherwise the order is saved, and the
fulfilment worker picks it up from the database, books a carrier and emails the customer that
the order is on its way.

## Files

```text
acme-shop/
├── api/
│   └── orders.py
├── worker/
│   └── fulfilment.py
└── emails/
    ├── back_order.html
    └── on_its_way.html
```
