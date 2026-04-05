import tiktoken
import re
from typing import List, Dict

class CodeChunker:
    def __init__(self, model="gpt-3.5-turbo"):
        self.tokenizer = tiktoken.encoding_for_model(model)
        self.chunk_size = 800
        self.chunk_overlap = 100

    def get_chunks(self, files_data: List[Dict]) -> List[Dict]:
        """
        Chunks file contents based on token counts while preserving context (file path).
        """
        all_chunks = []
        for file in files_data:
            content = file['content']
            path = file['path']
            
            # Simple chunking approach
            tokens = self.tokenizer.encode(content)
            
            for i in range(0, len(tokens), self.chunk_size - self.chunk_overlap):
                chunk_tokens = tokens[i:i + self.chunk_size]
                chunk_text = self.tokenizer.decode(chunk_tokens)
                
                all_chunks.append({
                    'path': path,
                    'content': f"--- FILE: {path} ---\n{chunk_text}",
                    'raw_content': chunk_text
                })
        return all_chunks

def retrieve_relevant_chunks(query: str, chunks: List[Dict], top_k: int = 5) -> List[Dict]:
    """
    Simple keyword-based retrieval as a fallback. 
    Ideally, this would use embeddings. 
    For a lightweight Streamlit app, we can use basic keyword scanning + frequency.
    """
    # Simple keyword frequency retrieval
    query_words = set(re.findall(r'\w+', query.lower()))
    scored_chunks = []
    
    for chunk in chunks:
        # Check relevance: how many query keywords are in the chunk?
        chunk_words = set(re.findall(r'\w+', chunk['content'].lower()))
        common_words = query_words.intersection(chunk_words)
        score = len(common_words)
        
        # Boost score if filename is mentioned in query
        if any(word in chunk['path'].lower() for word in query_words):
            score += 2
            
        if score > 0:
            scored_chunks.append((score, chunk))
            
    # Sort by score and take top_k
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    return [chunk for score, chunk in scored_chunks[:top_k]]
