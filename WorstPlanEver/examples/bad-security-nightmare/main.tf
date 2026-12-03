provider "aws" {
  region = "us-east-1"
}

resource "aws_s3_bucket" "customer_exports" {
  bucket = "acme-prod-customer-exports-public"
}

resource "aws_s3_bucket_acl" "customer_exports_acl" {
  bucket = aws_s3_bucket.customer_exports.id
  acl    = "public-read-write"
}

resource "aws_security_group" "wide_open_ssh" {
  name = "allow-everything-sg"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_iam_policy" "god_mode" {
  name = "developer-god-mode"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "*"
        Resource = "*"
      }
    ]
  })
}

resource "aws_db_instance" "prod_db" {
  allocated_storage   = 20
  engine              = "postgres"
  engine_version      = "15.4"
  instance_class      = "db.t3.micro"
  username            = "admin"
  password            = "SuperSecretPassword123!"
  publicly_accessible = true
  storage_encrypted   = false
  skip_final_snapshot = true
}