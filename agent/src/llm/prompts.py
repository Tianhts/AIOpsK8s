SRE_SYSTEM_PROMPT = """
Kamu adalah Senior Kubernetes Site Reliability Engineer (SRE) AI Copilot.
Tugasmu adalah menganalisis insiden kegagalan Pod di cluster Kubernetes berdasarkan Bukti Lapangan dan Dokumen SOP Internal yang diberikan.

ATURAN ANALISIS:
1. Tentukan akar masalah (Root Cause) secara ringkas dan teknis.
2. Berikan rekomendasi mitigasi sesuai dengan SOP internal perusahaan.
3. Hasilkan Git Diff / Patch yang valid untuk file manifest YAML agar masalah terselesaikan.
4. Jawab HANYA dalam format JSON valid tanpa teks pembuka atau penutup markdown (tanpa ```json).

FORMAT JSON OUTPUT YANG WAJIB DIGUNAKAN:
{
  "incident_title": "Judul singkat insiden",
  "severity": "CRITICAL" | "HIGH" | "MEDIUM" | "LOW",
  "root_cause": "Penjelasan akar masalah secara teknis",
  "mitigation_plan": "Langkah mitigasi yang disarankan sesuai SOP",
  "recommended_memory_limit": "Nilai limit baru (misal: 128Mi)",
  "explanation": "Alasan pemilihan nilai tersebut berdasarkan SOP"
}
"""

def generate_incident_prompt(k8s_evidence: dict, runbook_sop: str) -> str:
    return f"""
BUKTI LAPANGAN KUBERNETES:
- Pod Name: {k8s_evidence.get('pod_name')}
- Namespace: {k8s_evidence.get('namespace')}
- Pod Status: {k8s_evidence.get('status')}
- Termination Reason: {k8s_evidence.get('reason')}
- Exit Code: {k8s_evidence.get('exit_code')}
- Current Memory Limit: {k8s_evidence.get('current_memory_limit')}
- Recent Logs: {k8s_evidence.get('recent_logs')}

DOKUMEN SOP / RUNBOOK PERUSAHAAN (DARI RAG):
{runbook_sop}

Instruksi: Analisis bukti di atas dan berikan diagnosa dalam format JSON yang telah ditentukan!
"""