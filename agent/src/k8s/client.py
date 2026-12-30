from kubernetes import client, config
import json

class K8sInspector:
    def __init__(self):
        try:
            config.load_kube_config()
            self.v1 = client.CoreV1Api()
            print("✅ Berhasil terhubung ke Kubernetes Cluster!")
        except Exception as e:
            print(f"❌ Gagal koneksi ke K8s: {e}")
            raise e

    def get_pod_incident_details(self, pod_name: str, namespace: str = "default") -> dict:
        try:
            pod = self.v1.read_namespaced_pod(name=pod_name, namespace=namespace)
            
            # Ambil status container
            container_status = pod.status.container_statuses[0] if pod.status.container_statuses else None
            reason = "Unknown"
            exit_code = 0
            
            if container_status:
                if container_status.last_state and container_status.last_state.terminated:
                    reason = container_status.last_state.terminated.reason
                    exit_code = container_status.last_state.terminated.exit_code
                elif container_status.state and container_status.state.terminated:
                    reason = container_status.state.terminated.reason
                    exit_code = container_status.state.terminated.exit_code

            # Ambil konfigurasi limits memory
            container_spec = pod.spec.containers[0]
            limits = container_spec.resources.limits or {}
            current_memory_limit = limits.get("memory", "No limit specified")

            # Ambil log sebelum kontainer mati
            try:
                logs = self.v1.read_namespaced_pod_log(
                    name=pod_name, 
                    namespace=namespace, 
                    tail_lines=30,
                    previous=True
                )
            except Exception:
                logs = self.v1.read_namespaced_pod_log(name=pod_name, namespace=namespace, tail_lines=30)

            return {
                "pod_name": pod_name,
                "namespace": namespace,
                "status": pod.status.phase,
                "reason": reason,
                "exit_code": exit_code,
                "current_memory_limit": current_memory_limit,
                "recent_logs": logs.strip()
            }

        except Exception as e:
            return {"error": f"Gagal membaca pod {pod_name}: {str(e)}"}

if __name__ == "__main__":
    inspector = K8sInspector()
    incident = inspector.get_pod_incident_details("payment-service-oom")
    print("\n🔍 HASIL FORENSIK KUBERNETES:")
    print(json.dumps(incident, indent=2))