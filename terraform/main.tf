terraform {
  required_version = ">= 1.5.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "= 4.7.0"
    }
  }
}

provider "docker" {
  host = "unix://${pathexpand("~/.docker/run/docker.sock")}"
}

resource "docker_network" "employee_management" {
  name   = "employee-management-local"
  driver = "bridge"

  labels {
    label = "project"
    value = "employee-management-devsecops"
  }

  lifecycle {
    prevent_destroy = true
  }
}
