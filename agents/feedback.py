"""
Feedback generator using LangChain and Groq.
Generates detailed, structured feedback after interview completion.
"""

import os
import json
from typing import Dict, List
from langchain_groq import ChatGroq


class FeedbackGenerator:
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
                temperature=0.5  # Lower temperature for more consistent scoring
            )
        except:
            try:
                self.llm = ChatGroq(
                    model_name="llama3-70b-8192",
                    groq_api_key=self.groq_api_key,
                    temperature=0.5
                )
            except:
                self.llm = ChatGroq(
                    model_name="llama-3-8b-8192",
                    groq_api_key=self.groq_api_key,
                    temperature=0.5
                )
    
    def generate_feedback(
        self,
        conversation_history: List[Dict[str, str]],
        role: str,
        role_config: Dict
    ) -> Dict:
        """Generate comprehensive feedback based on the interview conversation."""
        
        # Format conversation for analysis
        conversation_text = "\n".join([
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in conversation_history
        ])
        
        evaluation_criteria = role_config.get("evaluation_criteria", {})
        
        prompt = f"""You are an expert interview evaluator. Analyze this mock interview for a {role_config.get('title', role)} position and provide detailed feedback.

Interview Conversation:
{conversation_text}

Evaluation Criteria:
- Technical: {evaluation_criteria.get('technical', 'Role-specific knowledge and skills')}
- Communication: {evaluation_criteria.get('communication', 'Clarity, articulation, listening')}
- Structure: {evaluation_criteria.get('structure', 'Organization, examples, completeness')}

Provide feedback in the following JSON format (respond ONLY with valid JSON, no markdown):
{{
  "summary": "A 2-3 sentence overall summary of the interview performance",
  "scores": {{
    "communication": <integer 1-10>,
    "structure": <integer 1-10>,
    "technical": <integer 1-10>
  }},
  "suggestions": [
    "Specific improvement point 1",
    "Specific improvement point 2",
    "Specific improvement point 3"
  ],
  "practice_prompt": "A single sentence prompt for the candidate to practice and improve"
}}

Be honest but constructive. Base scores on actual performance in the conversation."""
        
        try:
            response = self.llm.invoke(prompt)
            if hasattr(response, 'content'):
                response = response.content
            else:
                response = str(response)
            
            # Clean response - remove markdown code blocks if present
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            # Parse JSON
            feedback = json.loads(response)
            
            # Validate and ensure all required fields
            required_fields = ["summary", "scores", "suggestions", "practice_prompt"]
            for field in required_fields:
                if field not in feedback:
                    feedback[field] = self._get_default_value(field)
            
            # Ensure scores are integers in range 1-10
            if "scores" in feedback:
                for key in ["communication", "structure", "technical"]:
                    if key in feedback["scores"]:
                        score = int(feedback["scores"][key])
                        feedback["scores"][key] = max(1, min(10, score))
                    else:
                        feedback["scores"][key] = 5
            
            return feedback
            
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return self._generate_fallback_feedback(conversation_history)
        except Exception as e:
            return self._generate_fallback_feedback(conversation_history)
    
    def _get_default_value(self, field: str):
        """Get default value for missing feedback fields."""
        defaults = {
            "summary": "The interview showed a solid foundation with room for improvement in specific areas.",
            "scores": {"communication": 5, "structure": 5, "technical": 5},
            "suggestions": [
                "Provide more specific examples in your answers",
                "Structure responses using the STAR method (Situation, Task, Action, Result)",
                "Practice articulating technical concepts more clearly"
            ],
            "practice_prompt": "Practice explaining your past projects using the STAR method with specific metrics and outcomes."
        }
        return defaults.get(field, "")
    
    def _generate_fallback_feedback(self, conversation_history: List[Dict[str, str]]) -> Dict:
        """Generate basic feedback if AI generation fails."""
        num_answers = len([msg for msg in conversation_history if msg["role"] == "user"])
        
        return {
            "summary": f"You completed the interview with {num_answers} responses. Continue practicing to improve your interview skills.",
            "scores": {
                "communication": 6,
                "structure": 6,
                "technical": 6
            },
            "suggestions": [
                "Use the STAR method (Situation, Task, Action, Result) to structure your answers",
                "Include specific examples and metrics in your responses",
                "Practice explaining complex topics in simple terms"
            ],
            "practice_prompt": "Practice answering common interview questions using specific examples from your experience."
        }

