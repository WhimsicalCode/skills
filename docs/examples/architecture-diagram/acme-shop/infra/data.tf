# Where the data is kept: orders in Postgres, sessions in Redis, invoices in S3, and the queue between.
resource "aws_db_instance" "orders" {
  identifier           = "acme-prod-orders"
  engine               = "postgres"
  engine_version       = "16"
  instance_class       = "db.t4g.medium"
  db_subnet_group_name = "acme-prod-private"
  password             = var.db_password
}

resource "aws_elasticache_cluster" "sessions" {
  cluster_id        = "acme-prod-sessions"
  engine            = "redis"
  node_type         = "cache.t4g.small"
  subnet_group_name = "acme-prod-private"
}

resource "aws_sqs_queue" "orders" {
  name = "acme-prod-orders"
}

resource "aws_s3_bucket" "invoices" {
  bucket = "acme-prod-invoices"
}
