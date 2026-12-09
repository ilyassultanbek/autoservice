# Terraform арқылы инфрақұрылымның негізі құрылады:
#   желі + 2 volume + PostgreSQL контейнері + MinIO (Silo) контейнері.
# PostgreSQL порты сыртқа ашылмайды; MinIO консолі тек 127.0.0.1-де.

# ---------- Желі ----------
resource "docker_network" "backend" {
  name   = "${var.prefix}-net"
  driver = "bridge"
}

# ---------- Volume-дар (деректер контейнер өшсе де сақталады) ----------
resource "docker_volume" "pgdata" {
  name = "${var.prefix}-pgdata"
}

resource "docker_volume" "miniodata" {
  name = "${var.prefix}-miniodata"
}

# ---------- Кескіндер ----------
resource "docker_image" "postgres" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_image" "minio" {
  # MinIO 2026 ж. Docker Hub-тан кетті — қауымдастық форкы Silo
  name         = "pgsty/silo:RELEASE.2026-11-12T00-00-00Z"
  keep_locally = true
}

# ---------- PostgreSQL ----------
resource "docker_container" "db" {
  name    = "${var.prefix}-db"
  image   = docker_image.postgres.image_id
  restart = "unless-stopped"

  env = [
    "POSTGRES_DB=${var.postgres_db}",
    "POSTGRES_USER=${var.postgres_user}",
    "POSTGRES_PASSWORD=${var.postgres_password}",
  ]

  volumes {
    volume_name    = docker_volume.pgdata.name
    container_path = "/var/lib/postgresql/data"
  }

  networks_advanced {
    name    = docker_network.backend.name
    aliases = ["db"]
  }

  healthcheck {
    test     = ["CMD-SHELL", "pg_isready -U ${var.postgres_user} -d ${var.postgres_db}"]
    interval = "5s"
    timeout  = "3s"
    retries  = 10
  }
}

# ---------- MinIO (Silo) ----------
resource "docker_container" "minio" {
  name    = "${var.prefix}-minio"
  image   = docker_image.minio.image_id
  restart = "unless-stopped"
  command = ["server", "/data", "--console-address", ":9001"]

  env = [
    "MINIO_ROOT_USER=${var.minio_root_user}",
    "MINIO_ROOT_PASSWORD=${var.minio_root_password}",
  ]

  volumes {
    volume_name    = docker_volume.miniodata.name
    container_path = "/data"
  }

  ports {
    internal = 9001
    external = var.minio_console_port
    ip       = "127.0.0.1"
  }

  networks_advanced {
    name    = docker_network.backend.name
    aliases = ["minio"]
  }
}
