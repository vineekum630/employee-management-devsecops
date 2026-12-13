output "docker_network_name" {
  description = "The local Docker network used by the Compose application stack."
  value       = docker_network.employee_management.name
}
