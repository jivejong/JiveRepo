terraform {
  required_version = ">= 1.9.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  type        = string
  description = "AWS region where resources are deployed."
  default     = "us-east-1"
}

variable "bucket_name" {
  type        = string
  description = "Globally unique name for the encrypted application bucket."
  default     = "acme-prod-app-artifacts-mint"
}

variable "access_logs_bucket_id" {
  type        = string
  description = "Existing S3 bucket ID designated for server access logs."
  default     = "acme-prod-central-access-logs"
}

variable "vpc_id" {
  type        = string
  description = "Target VPC ID for the internal application security group."
  default     = "vpc-0123456789abcdef0"
}

resource "aws_kms_key" "artifacts" {
  description         = "KMS key for encrypting application artifact S3 objects."
  enable_key_rotation = true
}

resource "aws_s3_bucket" "artifacts" {
  bucket = var.bucket_name
}

resource "aws_s3_bucket_public_access_block" "artifacts" {
  bucket                  = aws_s3_bucket.artifacts.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id

  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = aws_kms_key.artifacts.arn
      sse_algorithm     = "aws:kms"
    }
  }
}

resource "aws_s3_bucket_logging" "artifacts" {
  bucket        = aws_s3_bucket.artifacts.id
  target_bucket = var.access_logs_bucket_id
  target_prefix = "s3-access-logs/"
}

resource "aws_security_group" "internal_app" {
  name        = "internal-app-sg"
  description = "Allows HTTPS traffic strictly within the private VPC CIDR."
  vpc_id      = var.vpc_id

  ingress {
    description = "Internal HTTPS ingress from VPC CIDR"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"]
  }

  egress {
    description = "Internal HTTPS egress to VPC CIDR"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"]
  }
}

output "artifacts_bucket_arn" {
  description = "ARN of the encrypted application artifacts bucket."
  value       = aws_s3_bucket.artifacts.arn
}