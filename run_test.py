from llama_index.core import VectorStoreIndex, Document
from typing import List, Dict

from .config import RAGConfig
from .llm_client import call_llm

class SelfReflectiveRAG:
    def __init__(self, index: VectorStoreIndex, cfg: RAGConfig):
        self.index = index
        self.cfg = cfg
        self.retriever = index.as_retriever(similarity_top_k=5)

    def retrieve_context(self, question: str) -> List[Document]:
        return self.retriever.retrieve(question)

    def generate_initial_answer(self, question: str, contexts: List[Document]) -> str:
        context_text = "\n---\n".join([c.get_content()[:800] for c in contexts])

        prompt = f"""Sen bir haber analiz asistanısın. Aşağıdaki bağlam bilgilerini kullanarak soruyu yanıtla.

BAĞLAM:
{context_text}

SORU: {question}

CEVAP (net ve öz şekilde):"""
        return call_llm(prompt, self.cfg, max_tokens=512)

    def reflect_on_answer(self, question: str, initial_answer: str, contexts: List[Document]) -> str:
        context_snippets = "\n".join([f"[{i + 1}] {c.get_content()[:400]}" for i, c in enumerate(contexts)])

        reflection_prompt = f"""Sen bir kalite kontrol uzmanısın. Aşağıdaki cevabı eleştirel gözle değerlendir.

SORU: {question}

ÜRETİLEN CEVAP:
{initial_answer}

BAĞLAM BİLGİLERİ:
{context_snippets}

GÖREV: Bu cevabı analiz et ve aşağıdaki kriterlere göre değerlendir:
1. Eksik bilgi var mı? (tarih, kaynak, detay eksikliği)
2. Bağlam ile tutarsızlık var mı?
3. Yanlış çıkarım veya genelleme yapılmış mı?
4. Belirsiz ifadeler kullanılmış mı?

ELEŞTİRİ VE ÖNERİLER (Maddeler halinde):"""
        return call_llm(reflection_prompt, self.cfg, max_tokens=400, temperature=self.cfg.REFLECTION_TEMPERATURE)

    def revise_answer(self, question: str, initial_answer: str, reflection: str, contexts: List[Document]) -> str:
        context_text = "\n---\n".join([c.get_content()[:800] for c in contexts])

        revision_prompt = f"""Sen bir editör ve fact-checker'sın. Aşağıdaki bilgileri kullanarak en doğru ve güvenilir nihai cevabı oluştur.

SORU: {question}

İLK YANIT (Düzeltilecek):
{initial_answer}

ELEŞTİRİ VE EKSİKLİKLER (Dikkate alınacak):
{reflection}

BAĞLAM (Ana kaynak):
{context_text}

GÖREV: Eleştirileri dikkate alarak, bağlam bilgilerine dayalı, net ve doğrulanabilir nihai cevabı yaz.
- Eksik bilgileri tamamla
- Yanlış çıkarımları düzelt
- Belirsiz ifadeleri netleştir

NİHAİ DÜZELTME CEVAP:"""
        return call_llm(revision_prompt, self.cfg, max_tokens=600)

    def run(self, question: str, verbose: bool = True) -> Dict[str, str]:
        if verbose: print("\n[1/4] Belgeler getiriliyor...")
        contexts = self.retrieve_context(question)
        if not contexts:
            return {
                "initial": "Uygun bilgi bulunamadı.",
                "reflection": "N/A",
                "final": "Maalesef veri tabanında bu soruyla ilgili bilgi bulunamadı."
            }

        if verbose: print("[2/4] İlk yanıt oluşturuluyor...")
        initial_answer = self.generate_initial_answer(question, contexts)

        if verbose: print("[3/4] Yanıt eleştiriliyor (Reflection)...")
        reflection = self.reflect_on_answer(question, initial_answer, contexts)

        if verbose: print("[4/4] Nihai yanıt (Revision) oluşturuluyor...")
        final_answer = self.revise_answer(question, initial_answer, reflection, contexts)

        return {
            "initial": initial_answer,
            "reflection": reflection,
            "final": final_answer
        }