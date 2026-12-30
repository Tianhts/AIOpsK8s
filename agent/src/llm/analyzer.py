import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))

import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from agent.src.llm.prompts import SRE_SYSTEM_PROMPT, generate_incident_prompt

load_dotenv()

class IncidentAnalyzer:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        
        # Jika ada API Key OpenAI
        if api_key and api_key != "your_openai_api_key_here":
            self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-thinking-exp",  # <--- Model AI penalaran tercanggih dari Google
            temperature=0.1,
            google_api_key=api_key
        )
            self.has_real_llm = True
            print("🤖 Menggunakan OpenAI API (gpt-4o-mini)")
        else:
            self.has_real_llm = False
            print("⚠️ Tidak ada OPENAI_API_KEY, menggunakan Mock AI SRE Engine untuk demonstrasi lokal.")

    def analyze(self, k8s_evidence: dict, runbook_sop: str) -> dict:
        prompt = generate_incident_prompt(k8s_evidence, runbook_sop)
        
        if self.has_real_llm:
            messages = [
                SystemMessage(content=SRE_SYSTEM_PROMPT),
                HumanMessage(content=prompt)
            ]
            response = self.llm.invoke(messages)
            try:
                # Bersihkan backtick jika ada
                clean_content = response.content.strip().replace("```json", "").replace("```", "")
                return json.loads(clean_content)
            except Exception:
                return {"raw_response": response.content}
        else:
            # Simulasi AI cerdas jika belum memasukkan API key
            return {
                "incident_title": f"OOMKilled on Pod {k8s_evidence.get('pod_name')}",
                "severity": "HIGH",
                "root_cause": f"Aplikasi mengalami Out of Memory (Exit Code 137). Kontainer dibatasi pada {k8s_evidence.get('current_memory_limit')} dan dimatikan paksa oleh Linux OOM Killer.",
                "mitigation_plan": "Naikkan limit memori sesuai SOP internal.",
                "recommended_memory_limit": "128Mi",
                "explanation": "Berdasarkan SOP Runbook OOMKilled: limit saat ini adalah 50Mi (<= 64Mi), sehingga eskalasi standar yang direkomendasikan adalah 128Mi."
            }

if __name__ == "__main__":
    from agent.src.k8s.client import K8sInspector
    from agent.src.rag.store import KnowledgeStore

    print("🚀 MENJALANKAN PIPELINE SRE COPILOT END-TO-END...")
    
    # 1. Ambil data dari K8s
    inspector = K8sInspector()
    evidence = inspector.get_pod_incident_details("payment-service-oom")
    
    # 2. Ambil SOP dari RAG
    store = KnowledgeStore()
    query = f"{evidence.get('reason')} {evidence.get('exit_code')} memory limit"
    sop = store.query_runbook(query)
    
    # 3. Analisis dengan AI
    analyzer = IncidentAnalyzer()
    report = analyzer.analyze(evidence, sop)
    
    print("\n📋 LAPORAN DIAGNOSA AI SRE COPILOT:")
    print("=" * 60)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("=" * 60)