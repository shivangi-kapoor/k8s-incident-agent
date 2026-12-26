locals {
  remaining_services = toset([
    "adservice",
    "cartservice",
    "checkoutservice",
    "currencyservice",
    "emailservice",
    "frontend",
    "productcatalogservice",
    "recommendationservice",
    "shippingservice"
  ])
}

resource "aws_ecr_repository" "services" {
  for_each = local.remaining_services

  name                 = "k8s-incident-agent/${each.key}"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false

  image_scanning_configuration {
    scan_on_push = true
  }
}
