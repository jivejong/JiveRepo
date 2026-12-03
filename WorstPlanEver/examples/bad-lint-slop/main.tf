provider "aws" {
  region = "us-east-1"
}

variable "environment" {
  default = "dev"
}

variable "totally_unused_variable" {
  default = "nobody-references-me"
}

locals {
  dead_local = "also-unused"
}

resource "aws_instance" "legacy_box" {
  ami           = "ami-0c55b159cbfafe1f0"
  instance_type = "t3.micro"

  root_block_device {
    volume_size = 20
    encrypted   = false
  }

  tags = {
    Name        = "${var.environment}-legacy-box"
    Environment = "${var.environment}"
  }
}