variable "docker_host" {
  description = "Docker API адресі (Windows: npipe, Linux/Mac: unix socket)"
  type        = string
  default     = "npipe:////.//pipe//docker_engine"
}

variable "prefix" {
  description = "Барлық ресурс атауының алдындағы префикс"
  type        = string
  default     = "autoservice-tf"
}

# ---------- PostgreSQL ----------
variable "postgres_db" {
  type    = string
  default = "autoservice"
}

variable "postgres_user" {
  type    = string
  default = "autoservice"
}

variable "postgres_password" {
  description = "terraform.tfvars ішінде беріледі (Git-ке түспейді)"
  type        = string
  sensitive   = true
}

# ---------- MinIO (Silo) ----------
variable "minio_root_user" {
  type    = string
  default = "minioadmin"
}

variable "minio_root_password" {
  type      = string
  sensitive = true
}

variable "minio_console_port" {
  description = "MinIO консолінің хосттағы порты (compose-пен соқтығыспау үшін 9101)"
  type        = number
  default     = 9101
}
