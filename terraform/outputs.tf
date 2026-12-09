output "network_name" {
  value = docker_network.backend.name
}

output "db_container" {
  value = docker_container.db.name
}

output "minio_container" {
  value = docker_container.minio.name
}

output "minio_console_url" {
  value = "http://localhost:${var.minio_console_port}"
}
