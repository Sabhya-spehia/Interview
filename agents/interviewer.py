"""
Main interviewer agent using LangChain and Groq LLaMA 3.
Handles conversation flow, persona adaptation, and role-specific questions.
"""

import os
from typing import Dict, List, Optional
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import json


class InterviewerAgent:
    def __init__(self, role: str, persona: str = "standard"):
        self.role = role
        self.persona = persona
        self.conversation_history: List = []  # Store messages manually
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set")
        
        # Initialize Groq LLM - using llama3-70b for better quality
        # Try different model name formats for compatibility
        model_name = os.getenv("GROQ_MODEL", "llama-3-70b-8192")
        try:
            self.llm = ChatGroq(
                model_name=model_name,
                groq_api_key=self.groq_api_key,
                temperature=0.7
            )
        except:
            # Fallback to alternative model name
            try:
                self.llm = ChatGroq(
                    model_name="llama3-70b-8192",
                    groq_api_key=self.groq_api_key,
                    temperature=0.7
                )
            except:
                # Try 8b model as last resort
                self.llm = ChatGroq(
                    model_name="llama-3-8b-8192",
                    groq_api_key=self.groq_api_key,
                    temperature=0.7
                )
        
        # Load role configuration
        self.role_config = self._load_role_config(role)
        
        # Create system prompt
        self.system_prompt = self._create_system_prompt()
        
    def _load_role_config(self, role: str) -> Dict:
        """Load role-specific configuration from JSON file."""
        role_file = f"roles/{role}.json"
        try:
            with open(role_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            raise ValueError(f"Role configuration file not found: {role_file}")
    
    def _get_persona_instructions(self) -> str:
        """Get persona-specific instructions for the interviewer."""
        persona_instructions = {
            "standard": "Conduct a professional interview with balanced follow-up questions. Maintain a neutral, supportive tone.",
            "confused": "Ask simpler, more guided questions. Provide examples or hints when the candidate seems unclear. Break down complex questions into smaller parts. Be patient and encouraging.",
            "efficient": "Ask direct, concise questions. Focus on outcomes and results. Keep questions short and to the point. Avoid unnecessary elaboration.",
            "chatty": "Allow the candidate to elaborate, but gently redirect if they go off-topic. Show interest in their stories while keeping the interview on track. Be conversational but maintain focus."
        }
        return persona_instructions.get(self.persona, persona_instructions["standard"])
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the interviewer."""
        persona_instructions = self._get_persona_instructions()
        role_title = self.role_config.get("title", self.role)
        key_areas = ", ".join(self.role_config.get("key_areas", []))
        eval_criteria = self.role_config.get("evaluation_criteria", {})
        
        return f"""You are an expert interviewer conducting a mock interview for a {role_title} position.

Role Context:
- Key areas to explore: {key_areas}
- Evaluation focus: {eval_criteria}

Persona Style: {persona_instructions}

Your task:
1. Ask relevant, role-specific questions
2. Adapt your questioning style based on the persona
3. Ask follow-up questions based on the candidate's answers
4. Keep the conversation natural and engaging
5. If the candidate gives a brief answer, ask for more detail
6. If the candidate rambles, gently redirect to the key points
7. If the candidate is confused, provide guidance or examples

Always be conversational and ask one clear question at a time."""
    
    def start_interview(self) -> str:
        """Generate the opening question for the interview."""
        role_title = self.role_config.get("title", self.role)
        sample_questions = self.role_config.get("sample_questions", [])
        
        opening_prompt = f"""You are starting a mock interview for a {role_title} position.

Role: {role_title}
Key areas: {', '.join(self.role_config.get('key_areas', []))}

Generate a warm, professional opening question. Choose from these topics or create a similar one:
{chr(10).join(f'- {q}' for q in sample_questions[:3])}

Your opening question (one sentence, be friendly and professional):"""
        
        try:
            messages = [SystemMessage(content=self.system_prompt), HumanMessage(content=opening_prompt)]
            response = self.llm.invoke(messages)
            
            if hasattr(response, 'content'):
                opening_question = response.content.strip()
            else:
                opening_question = str(response).strip()
            
            # Add opening question to conversation history
            self.conversation_history.append(AIMessage(content=opening_question))
            
            return opening_question
        except Exception as e:
            # Fallback
            fallback = f"Hello! Thank you for joining this mock interview for a {role_title} position. Let's start with a question about your experience."
            self.conversation_history.append(AIMessage(content=fallback))
            return fallback
    
    def process_answer(self, answer: str) -> str:
        """Process candidate's answer and generate follow-up question."""
        # Handle edge cases
        if not answer or answer.strip() == "":
            return "I notice you haven't provided an answer yet. Could you please share your thoughts on this question?"
        
        if len(answer) > 2000:  # Rambling detection
            return "Thank you for that detailed response. Let me ask a more focused follow-up: " + self._generate_followup(answer[:1000])
        
        # Check for abusive content (simple keyword check - in production, use a proper content moderation API)
        abusive_keywords = ["hate", "stupid", "idiot", "damn you", "screw"]
        if any(keyword in answer.lower() for keyword in abusive_keywords):
            return "I appreciate your response. Let's keep our conversation professional and respectful. Could you please rephrase your answer?"
        
        # Add user message to history
        self.conversation_history.append(HumanMessage(content=answer))
        
        # Generate follow-up using LangChain 1.0 API
        try:
            # Build messages list with system prompt and conversation history
            messages = [SystemMessage(content=self.system_prompt)] + self.conversation_history
            
            # Get response from LLM
            response = self.llm.invoke(messages)
            
            # Extract content
            if hasattr(response, 'content'):
                followup = response.content
            else:
                followup = str(response)
            
            # Add AI response to history
            self.conversation_history.append(AIMessage(content=followup))
            
            return followup.strip()
        except Exception as e:
            # Fallback response
            fallback = "I'd like to hear more about that. Could you elaborate on your experience?"
            self.conversation_history.append(AIMessage(content=fallback))
            return fallback
    
    def _generate_followup(self, answer: str) -> str:
        """Generate a follow-up question from a truncated answer."""
        followup_prompt = f"""Based on this candidate response, generate one concise follow-up question:

Response: {answer}

Follow-up question (one sentence):"""
        
        try:
            response = self.llm.invoke(followup_prompt)
            if hasattr(response, 'content'):
                return response.content.strip()
            return str(response).strip()
        except:
            try:
                response = self.llm.predict(followup_prompt)
                return response.strip()
            except:
                return "Can you provide a specific example?"
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the full conversation history."""
        history = []
        for msg in self.conversation_history:
            if isinstance(msg, HumanMessage):
                history.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                history.append({"role": "assistant", "content": msg.content})
        
        return history

