# Checkout at Acme Tickets

How a ticket purchase goes through. Acme Tickets, Globex Pay and Initech Mail are fictional.

The buyer picks their seats in the web app and clicks Pay. The web app asks the Orders API to
create the order. The API holds the seats in the database for 10 minutes, then asks Globex Pay
for a checkout session. Globex Pay answers with a payment page link, which the API passes back
to the web app, and the web app sends the buyer there.

The buyer enters their card on Globex Pay's page, and Globex Pay sends them back to the web
app's "Processing" page. While it's open, the web app asks the Orders API for the order's status
every 2 seconds, until the order is paid or failed.

Globex Pay tells the Orders API the result with a webhook. The API checks the webhook's
signature first and refuses it with a 400 if it doesn't match. Otherwise it saves the result
and answers Globex Pay with a 200.

If the payment went through, the API marks the order paid in the database and asks Initech Mail
to email the tickets to the buyer. The web app shows the tickets.

If the payment failed, the API releases the seats and marks the order failed. The web app shows
"Payment failed" with a button to try again.
