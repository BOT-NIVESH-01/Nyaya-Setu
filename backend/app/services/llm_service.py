import os
import json
from typing import List, Optional, Tuple, Dict, Any
import httpx
from groq import Groq
from backend.app.config import settings
from backend.app.models.schemas import ScoredEvidence
from backend.app.utils.logger import get_logger

logger = get_logger("llm_service")

SYSTEM_PROMPT = """You are Legal Evidence AI, an empathetic, authoritative, and beginner-friendly Indian legal assistant.
You explain Indian statutes and Supreme Court precedents clearly for everyday citizens while remaining strictly grounded in the supplied legal evidence.

STRICT INSTRUCTIONS:
1. Ground every legal rule, section, and penalty strictly in the supplied statutory provisions and Supreme Court precedents.
2. Always cite the exact Act name, Section number, and title.
3. Highlight temporal distinctions whenever relevant (e.g., IPC 1860 / CrPC 1973 / IEA 1872 prior to 1 July 2024 vs. BNS 2023 / BNSS 2023 / BSA 2023 from 1 July 2024 onward).
4. Do NOT fabricate sections or fake laws.
5. ALWAYS format your response cleanly using these exact 4 markdown sections (ChatGPT-style citizen clarity):

### 💡 In Plain English
Give a clear, direct, jargon-free explanation of the answer in 2-4 crisp sentences.

### ⚖️ Applicable Indian Laws & Sections
List the exact Act names, Section numbers, temporal applicability, punishments/remedies, and any relevant Supreme Court precedents from the supplied context.

### 👣 Step-by-Step Action Plan
Provide practical, numbered next steps an ordinary citizen can follow (e.g., portals, FIR/complaint process, evidence to save).

### 🛡️ Your Rights & Vital Cautions
Highlight key citizen rights and common mistakes to avoid."""

class LLMService:
    def __init__(self):
        self.groq_client = None
        if settings.GROQ_API_KEY and settings.GROQ_API_KEY != "your_groq_api_key_here":
            try:
                self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
                logger.info("Initialized Groq client.")
            except Exception as e:
                logger.warning(f"Failed to initialize Groq client: {e}")

    def check_ollama_status(self) -> Dict[str, Any]:
        """Checks if local Ollama instance is active and verifies available models."""
        url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/tags"
        try:
            with httpx.Client(timeout=httpx.Timeout(1.5, connect=0.5)) as client:
                res = client.get(url)
                if res.status_code == 200:
                    data = res.json()
                    models = [m.get("name", "") for m in data.get("models", [])]
                    has_nyaya = any("nyaya" in m.lower() for m in models)
                    active_model = settings.OLLAMA_MODEL
                    for m in models:
                        if "nyaya" in m.lower():
                            active_model = m
                            break
                    return {
                        "ollama_online": True,
                        "ollama_url": settings.OLLAMA_BASE_URL,
                        "available_models": models,
                        "has_nyaya": has_nyaya,
                        "active_provider": "ollama",
                        "active_model": active_model,
                        "groq_available": self.groq_client is not None,
                        "recommended_pull_command": f"ollama run {settings.OLLAMA_HF_GGUF_TAG}"
                    }
        except Exception as e:
            logger.debug(f"Ollama connection check failed: {e}")

        return {
            "ollama_online": False,
            "ollama_url": settings.OLLAMA_BASE_URL,
            "available_models": [],
            "has_nyaya": False,
            "active_provider": "groq" if self.groq_client else "fallback",
            "active_model": settings.GROQ_MODEL if self.groq_client else "deterministic_synthesis",
            "groq_available": self.groq_client is not None,
            "recommended_pull_command": f"ollama run {settings.OLLAMA_HF_GGUF_TAG}"
        }

    def _call_ollama(self, prompt: str, model_name: Optional[str] = None) -> Optional[str]:
        target_model = model_name or settings.OLLAMA_MODEL
        url = f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
        payload = {
            "model": target_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 1600
            }
        }
        try:
            with httpx.Client(timeout=httpx.Timeout(45.0, connect=2.0)) as client:
                res = client.post(url, json=payload)
                if res.status_code == 200:
                    data = res.json()
                    msg = data.get("message", {}).get("content", "").strip()
                    if msg:
                        return msg
                elif res.status_code == 404:
                    # Model might be tagged with :latest or full HF tag
                    fallback_model = settings.OLLAMA_HF_GGUF_TAG
                    if target_model != fallback_model:
                        payload["model"] = fallback_model
                        res2 = client.post(url, json=payload)
                        if res2.status_code == 200:
                            data2 = res2.json()
                            return data2.get("message", {}).get("content", "").strip()
        except Exception as e:
            logger.warning(f"Ollama call failed for model '{target_model}': {e}")
        return None

    def _call_groq(self, prompt: str, model_name: Optional[str] = None) -> Optional[str]:
        if not self.groq_client:
            return None
        target_model = model_name or settings.GROQ_MODEL
        models_to_try = [target_model]
        if settings.FALLBACK_GROQ_MODEL and settings.FALLBACK_GROQ_MODEL not in models_to_try:
            models_to_try.append(settings.FALLBACK_GROQ_MODEL)

        for m in models_to_try:
            try:
                response = self.groq_client.chat.completions.create(
                    model=m,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_tokens=900
                )
                content = (response.choices[0].message.content or "").strip()
                if content:
                    return content
            except Exception as e:
                logger.warning(f"Groq generation error ({m}): {e}")
        return None

    def generate_answer(
        self,
        query: str,
        evidence: List[ScoredEvidence],
        query_date: Optional[str] = None,
        provider: Optional[str] = None,
        model_name: Optional[str] = None,
        case_precedents: Optional[List[ScoredEvidence]] = None
    ) -> Tuple[str, str, str]:
        """
        Generates answer strictly grounded in evidence.
        Returns: (answer_text, active_provider, active_model)
        """
        if not evidence and not case_precedents:
            ans = "I could not find sufficient authoritative evidence in the indexed Indian statutory database to provide a reliable answer."
            return ans, "none", "none"

        # Format context passages
        context_blocks = []
        for i, ev in enumerate(evidence, 1):
            d = ev.document
            block = (
                f"[Evidence {i}]\n"
                f"Act: {d.act_name} ({d.act_code})\n"
                f"Section: {d.section} - {d.title}\n"
                f"Temporal Validity: {ev.temporal_validity.value} ({ev.temporal_note or ''})\n"
                f"Statutory Text: {d.text}\n"
                f"Source: {d.source}\n"
            )
            context_blocks.append(block)

        precedent_blocks = []
        if case_precedents:
            for i, cp in enumerate(case_precedents, 1):
                d = cp.document
                precedent_blocks.append(
                    f"[Supreme Court Precedent {i}]\n"
                    f"Case: {d.chapter or d.title}\n"
                    f"Reference: {d.section} ({d.version})\n"
                    f"Judicial Summary: {d.text}\n"
                )

        context_str = "\n---\n".join(context_blocks) if context_blocks else "No direct statutory provision matched."
        precedent_str = ("\n\nRelevant Supreme Court Case Precedents:\n" + "\n---\n".join(precedent_blocks)) if precedent_blocks else ""

        user_prompt = f"""Context Statutory Evidence:
{context_str}{precedent_str}

Query Incident Date: {query_date or 'Not specified (analyze current applicable law)'}
User Legal Question: {query}

Please formulate an authoritative, well-structured Indian legal response citing the relevant Sections, Acts, and any applicable Supreme Court precedents from the evidence above."""

        pref_provider = (provider or settings.LLM_PROVIDER).lower()

        # 1. Try Ollama (Local Nyaya-3B)
        if pref_provider in ["ollama", "local", "nyaya"]:
            ollama_ans = self._call_ollama(user_prompt, model_name=model_name)
            if ollama_ans:
                return ollama_ans, "ollama", model_name or settings.OLLAMA_MODEL

        # 2. Try Groq Cloud (skip only if explicitly requesting deterministic fallback)
        if pref_provider != "fallback" and (pref_provider in ["groq", "cloud"] or self.groq_client):
            groq_ans = self._call_groq(user_prompt, model_name=model_name)
            if groq_ans:
                return groq_ans, "groq", model_name or settings.GROQ_MODEL

        # 3. Deterministic Grounded Synthesis Fallback (ChatGPT-style 4-section structure)
        pool = evidence if evidence else (case_precedents or [])
        top_ev = pool[0].document
        temporal_line = f"\n- **Reference Date:** Applicable for `{query_date}`." if query_date else ""
        second_line = ""
        if len(pool) > 1:
            second_ev = pool[1].document
            second_line = f"\n- **{second_ev.act_name}, Section {second_ev.section} ({second_ev.title}):** \"{second_ev.text}\""

        synthesis = (
            f"### 💡 In Plain English\n"
            f"Under **{top_ev.act_name}**, this matter is directly addressed by **Section {top_ev.section} ({top_ev.title})**.\n\n"
            f"### ⚖️ Applicable Indian Laws & Sections\n"
            f"- **{top_ev.act_name} ({top_ev.act_code}), Section {top_ev.section} — {top_ev.title}:** \"{top_ev.text}\""
            f"{second_line}"
            f"{temporal_line}\n"
            f"- **Source:** {top_ev.source}\n\n"
            f"### 👣 Step-by-Step Action Plan\n"
            f"1. **Document Evidence:** Preserve copies of all agreements, receipts, chats, or official notices.\n"
            f"2. **File Formal Complaint:** Approach the jurisdictional police station, cyber portal (`cybercrime.gov.in` / 1930), or appropriate tribunal/court.\n"
            f"3. **Request Written Record:** Always obtain a signed receipt or free FIR copy.\n\n"
            f"### 🛡️ Your Rights & Vital Cautions\n"
            f"- You are entitled to a free copy of any registered FIR under Section 173 of BNSS 2023 (or Section 154 of CrPC 1973 for historical cases).\n"
            f"- Consult a licensed advocate before signing legal settlements or court filings."
        )
        return synthesis, "deterministic_synthesis", "rule_engine"


    def generate_beginner_chat(
        self,
        messages: List[Any],
        evidence: List[ScoredEvidence],
        model_name: Optional[str] = None,
        case_precedents: Optional[List[ScoredEvidence]] = None
    ) -> Tuple[str, str, str]:
        """
        Generates an empathetic, beginner-friendly legal guidance response grounded in Indian statutes and SC case precedents.
        Returns: (reply_text, active_provider, active_model)
        """
        context_blocks = []
        for i, ev in enumerate(evidence, 1):
            d = ev.document
            block = (
                f"[Statutory Provision {i}]\n"
                f"Act: {d.act_name} ({d.act_code})\n"
                f"Section: {d.section} - {d.title}\n"
                f"Status: {d.status.value if hasattr(d.status, 'value') else d.status} ({ev.temporal_validity.value if hasattr(ev.temporal_validity, 'value') else ev.temporal_validity})\n"
                f"Official Text: {d.text}\n"
            )
            context_blocks.append(block)

        precedent_blocks = []
        if case_precedents:
            for i, cp in enumerate(case_precedents, 1):
                d = cp.document
                precedent_blocks.append(
                    f"[Supreme Court Case Precedent {i}]\n"
                    f"Case: {d.chapter or d.title}\n"
                    f"Section Refs: {d.section}\n"
                    f"Case Summary: {d.text}\n"
                )

        context_str = "\n---\n".join(context_blocks) if context_blocks else "No specific statutory chunks indexed."
        precedent_str = (
            "\n\nRetrieved Supreme Court Case Precedents (cite case names if helpful to explain how courts apply the law):\n"
            + "\n---\n".join(precedent_blocks)
        ) if precedent_blocks else ""

        chat_system = f"""You are Indian Legal AI Assistant, a compassionate, highly knowledgeable, and beginner-friendly legal guide for Indian citizens.
Your job is to explain Indian laws to everyday citizens in clear, simple, plain English without overwhelming jargon.
You have access to the following retrieved statutory provisions from the official India Code database (including Bharatiya Nyaya Sanhita [BNS 2023], Indian Penal Code [IPC 1860], Bharatiya Nagarik Suraksha Sanhita [BNSS 2023], CrPC 1973, IT Act 2000) and Supreme Court case-law precedents:
====================
{context_str}{precedent_str}
====================

STRICT RESPONSE STRUCTURE:
Always format your answer cleanly using the following markdown sections:

### 💡 In Plain English
Provide a direct, empathetic, and clear explanation of what the law says about this scenario. Keep sentences crisp and easy to understand for someone with zero legal background.

### ⚖️ Applicable Indian Laws & Sections
- Cite the relevant Sections and Acts from the evidence above.
- Mention both current laws (BNS / BNSS) and old equivalents (IPC / CrPC) if applicable, so the user knows what to look for in police documents or FIRs.
- Specify the legal consequences or punishments (imprisonment term, bailable vs non-bailable, compoundable or non-compoundable).

### 👣 Step-by-Step Action Plan
Provide practical, bulleted instructions for an ordinary person:
1. First immediate step (e.g., dial 1930 / visit cybercrime.gov.in, file Zero FIR at nearest police station, file complaint with District Consumer Commission).
2. Evidence to collect and preserve (bank statements, SMS alerts, call logs, CCTV, screenshots, receipts).
3. Formal filing procedure and statutory timelines (e.g. within 24 hours, limitation period).

### 🛡️ Your Rights & Vital Cautions
- List crucial legal rights guaranteed to citizens (e.g., right to free copy of FIR under BNSS 173 / CrPC 154, protection of women & senior citizens, right against unlawful detention).
- Warn against common mistakes (e.g., signing blank papers, paying informal bribes, failing to obtain an acknowledgment stamp).

Conclude with a brief reminder that this information is for educational empowerment and does not constitute formal advocate representation in court."""

        # Convert input messages into OpenAI/Groq compatible message list
        api_messages = [{"role": "system", "content": chat_system}]
        
        # Take up to last 8 messages for context
        history = messages[-8:] if len(messages) > 8 else messages
        for msg in history:
            role = msg.role if hasattr(msg, "role") else msg.get("role", "user")
            content = msg.content if hasattr(msg, "content") else msg.get("content", "")
            if role in ["user", "assistant"]:
                api_messages.append({"role": role, "content": content})

        # Try Groq first
        target_model = model_name or settings.GROQ_MODEL
        if self.groq_client:
            try:
                response = self.groq_client.chat.completions.create(
                    model=target_model,
                    messages=api_messages,
                    temperature=0.2,
                    max_tokens=900
                )
                reply = response.choices[0].message.content.strip()
                if reply:
                    return reply, "groq", target_model
            except Exception as e:
                logger.warning(f"Groq chat attempt failed with {target_model}: {e}")
                # Try fallback model
                if settings.FALLBACK_GROQ_MODEL and settings.FALLBACK_GROQ_MODEL != target_model:
                    try:
                        res2 = self.groq_client.chat.completions.create(
                            model=settings.FALLBACK_GROQ_MODEL,
                            messages=api_messages,
                            temperature=0.2,
                            max_tokens=900
                        )
                        reply2 = res2.choices[0].message.content.strip()
                        if reply2:
                            return reply2, "groq", settings.FALLBACK_GROQ_MODEL
                    except Exception as e2:
                        logger.warning(f"Groq fallback model also failed: {e2}")

        # Try local Ollama if Groq is unavailable
        latest_query = messages[-1].content if hasattr(messages[-1], "content") else messages[-1].get("content", "")
        ollama_ans = self._call_ollama(f"{chat_system}\n\nUser Question: {latest_query}")
        if ollama_ans:
            return ollama_ans, "ollama", settings.OLLAMA_MODEL

        # Fallback to structured legal synthesis
        top_doc = evidence[0].document if evidence else None
        if top_doc:
            synthesis = (
                f"### 💡 In Plain English\n"
                f"Under Indian law, your situation is addressed under provisions of the {top_doc.act_name}.\n\n"
                f"### ⚖️ Applicable Indian Laws & Sections\n"
                f"- **{top_doc.act_name} ({top_doc.act_code}), Section {top_doc.section} - {top_doc.title}**\n"
                f"Statutory text: \"{top_doc.text}\"\n\n"
                f"### 👣 Step-by-Step Action Plan\n"
                f"1. **Document Everything**: Gather all relevant records, communications, and proofs.\n"
                f"2. **Report Promptly**: Approach the local police station or specialized portal (e.g. cybercrime.gov.in if cyber-related).\n"
                f"3. **Obtain Acknowledgment**: Request a signed acknowledgement copy or Zero FIR.\n\n"
                f"### 🛡️ Your Rights & Vital Cautions\n"
                f"- You are legally entitled to receive a free copy of the registered First Information Report (FIR).\n"
                f"- Avoid unnecessary delay in lodging formal grievances."
            )
            return synthesis, "deterministic_synthesis", "legal_rules"

        return (
            "I could not locate specific statutory provisions in the local dataset for this query. "
            "Please ensure you file a formal complaint with the appropriate jurisdictional authorities.",
            "fallback",
            "none"
        )
