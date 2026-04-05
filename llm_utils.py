import os
from openai import OpenAI
from typing import List, Dict

class LlamaClient:
    def __init__(self, api_key: str, base_url: str, model_name: str):
        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )
        self.model_name = model_name

    def generate_response(self, context_chunks: List[Dict], user_query: str, chat_history: List[Dict]) -> str:
        """
        Generates response from Llama API based on code context and chat history.
        """
        # Construct dynamic context message
        context_str = "\n\n".join([chunk['content'] for chunk in context_chunks])
        
        system_prompt = f"""
        You are an expert senior software engineer assistant helping the user explore a GitHub repository.
        Your tone is helpful, professional, and insightful.
        You have been provided with relevant segments of the codebase below:
        
        {context_str}
        
        Instructions:
        1. Base your answer on the provided context where possible.
        2. If relevant code or logic is missing, mention it politely.
        3. Explain logic concisely but thoroughly.
        4. When referencing files, include their paths.
        5. Point out best practices or potential improvements if you see them.
        6. Use markdown formatting for code snippets.
        7. If a clarifying question is needed to provide a better answer, ask it.
        """
        
        messages = [{"role": "system", "content": system_prompt}]
        
        # Include chat history (trim to last 5 exchanges to avoid context overflow)
        messages.extend(chat_history[-5:])
        
        # Add current user query
        messages.append({"role": "user", "content": user_query})
        
        try:
            completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.2,
                top_p=0.7,
                max_tokens=2048,
                stream=True # ENABLE STREAMING
            )
            
            for chunk in completion:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            yield f"Error communicating with Llama API: {str(e)}"
