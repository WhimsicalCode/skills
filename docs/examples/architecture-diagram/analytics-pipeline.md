# Globex product analytics: how the data flows

Globex's mobile app and web app send usage events (screens viewed, buttons tapped, purchases) to
the Events API, a Go service behind an API gateway on AWS. The Events API checks each event
against its schema, drops anything malformed, and writes the rest to a Kafka topic, `raw-events`,
on Amazon MSK.

A Flink job reads `raw-events`, removes personal data (emails, names, exact locations) and adds
the user's plan and country from the Accounts service, which it calls over HTTP and caches for an
hour. It writes the cleaned events to a second topic, `clean-events`.

Two consumers read `clean-events`:

- a loader that writes them to Snowflake every five minutes, where the data team's dbt models build
  daily tables;
- the Alerts service, which watches for a drop in purchases over 15 minutes and pages the on-call
  engineer through PagerDuty.

Metabase reads the daily tables in Snowflake for the dashboards the product team uses. Raw events
are kept in S3 for 30 days, copied there by a Kafka connector, so a bad Flink release can be
replayed.

Everything runs in Globex's production AWS account, in one VPC, except Snowflake, Metabase Cloud
and PagerDuty, which are outside services.
