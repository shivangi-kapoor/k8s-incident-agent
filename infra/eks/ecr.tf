resource "aws_ecr_repository" "payment" {
  name                 = "k8s-incident-agent/paymentservice"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false

  image_scanning_configuration {
    scan_on_push = true
  }
}

output "payment_repository_url" {
  value = aws_ecr_repository.payment.repository_url
}
