"""
Follow-up question generator using LangChain and Groq.
Generates intelligent, context-aware follow-up questions.
"""

import os
from typing import Dict, List
from langchain_groq import ChatGroq


class FollowUpGenerator:
    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set")
        
        # Initialize Groq LLM with fallback options
        model_name = os.getenv("GROQ_MODEL", "llama-3-70b-8192")
        try:
            self.llm = ChatGroq(
                model_name=model_name,
                groq_api_key=self.groq_api_key,
                temperature=0.8
            )
        except:
            try:
                self.llm = ChatGroq(
                    model_name="llama3-70b-8192",
                    groq_api_key=self.groq_api_key,
                    temperature=0.8
                )
            except:
                self.llm = ChatGroq(
                    model_name="llama-3-8b-8192",
                    groq_api_key=self.groq_api_key,
                    temperature=0.8
                )
    
    def generate_followup(
        self,
        previous_question: str,
        candidate_answer: str,
        role: str,
        persona: str,
        conversation_context: List[Dict[str, str]]
    ) -> str:
        """Generate a context-aware follow-up question."""
        
        persona_style = {
            "confused": "Ask a simpler, more guided question. Provide an example or hint.",
            "efficient": "Ask a direct, concise follow-up. Focus on outcomes.",
            "chatty": "Allow elaboration but gently guide back to key points.",
            "standard": "Ask a balanced, professional follow-up question."
        }.get(persona, "Ask a balanced, professional follow-up question.")
        
        context_summary = "\n".join([
            f"{msg['role']}: {msg['content'][:100]}"
            for msg in conversation_context[-4:]  # Last 4 messages for context
        ])
        
        prompt = f"""You are generating a follow-up question for a {role} interview.

Previous question: {previous_question}
Candidate's answer: {candidate_answer}

Persona style: {persona_style}

Recent conversation context:
{context_summary}

Generate ONE follow-up question that:
1. Builds on the candidate's answer
2. Explores deeper into their experience
3. Matches the persona style
4. Is relevant to the {role} role

Follow-up question (one sentence, be natural and conversational):"""
        
        try:
            response = self.llm.invoke(prompt)
            if hasattr(response, 'content'):
                return response.content.strip()
            return str(response).strip()
        except Exception as e:
            try:
                response = self.llm.predict(prompt)
                return response.strip()
            except:
                return "Can you tell me more about that experience?"

