# The two services, on ECS Fargate in the private subnets.
resource "aws_ecs_cluster" "main" {
  name = "acme-prod"
}

resource "aws_ecs_service" "api" {
  name          = "orders-api"
  cluster       = aws_ecs_cluster.main.id
  desired_count = 3
  launch_type   = "FARGATE"

  network_configuration {
    subnets = module.vpc.private_subnets
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "api"
    container_port   = 4000
  }
}

resource "aws_ecs_service" "worker" {
  name          = "fulfilment-worker"
  cluster       = aws_ecs_cluster.main.id
  desired_count = 2
  launch_type   = "FARGATE"

  network_configuration {
    subnets = module.vpc.private_subnets
  }
}
