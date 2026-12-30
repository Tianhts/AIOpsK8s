# Runbook: Penanganan Insiden OOMKilled (Exit Code 137)

## Deskripsi Masalah
OOMKilled terjadi ketika kontainer menggunakan RAM melebihi batas resources.limits.memory pada manifest Kubernetes. Kernel Linux mematikan proses dengan Exit Code 137.

## Prosedur Mitigasi Standar
1. Cek nilai memory limit saat ini pada manifest pod atau deployment.
2. Aturan kenaikan kapasitas:
   - Jika limit saat ini <= 64Mi, naikkan menjadi 128Mi.
   - Jika limit saat ini <= 128Mi, naikkan menjadi 256Mi.
3. Buat Pull Request untuk memperbarui konfigurasi memory limit ke nilai baru.