# What the internet reaches: CloudFront for the storefront, and a load balancer for the API.
resource "aws_cloudfront_distribution" "storefront" {
  enabled = true

  origin {
    origin_id   = "storefront"
    domain_name = aws_s3_bucket.storefront.bucket_regional_domain_name
  }

  origin {
    origin_id   = "api"
    domain_name = aws_lb.api.dns_name
  }

  ordered_cache_behavior {
    path_pattern     = "/api/*"
    target_origin_id = "api"
  }
}

resource "aws_s3_bucket" "storefront" {
  bucket = "acme-prod-storefront"
}

resource "aws_lb" "api" {
  name               = "acme-prod-api"
  load_balancer_type = "application"
  subnets            = module.vpc.public_subnets
}

resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.api.arn
  port              = 443
  protocol          = "HTTPS"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.api.arn
  }
}

resource "aws_lb_target_group" "api" {
  name        = "acme-prod-api"
  port        = 4000
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = module.vpc.vpc_id
}
