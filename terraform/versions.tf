terraform {
  required_version = ">= 1.5"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# Windows-тағы Docker Desktop-қа қосылу
provider "docker" {
  host = var.docker_host
}
