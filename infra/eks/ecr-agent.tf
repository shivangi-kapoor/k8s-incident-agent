resource "aws_ecr_repository" "agent" {
  name                 = "k8s-incident-agent/investigator"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false

  image_scanning_configuration {
    scan_on_push = true
  }
}
