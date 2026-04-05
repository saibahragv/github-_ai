import requests
import base64
import os
from typing import List, Dict, Optional
import streamlit as st
from concurrent.futures import ThreadPoolExecutor, as_completed

class GitHubClient:
    def __init__(self, token: str):
        self.headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
        self.base_url = "https://api.github.com/repos"

    def fetch_repo_files(self, owner: str, repo: str) -> List[Dict]:
        """
        Fetches file structure and content from GitHub API.
        """
        files_data = []
        try:
            # Use GitHub Tree API to get all recursive files
            branch = self._get_default_branch(owner, repo)
            tree_url = f"{self.base_url}/{owner}/{repo}/git/trees/{branch}?recursive=1"
            response = requests.get(tree_url, headers=self.headers)
            response.raise_for_status()
            
            tree = response.json().get('tree', [])
            
            # Filter files (extensions: .py, .js, .ts, .md, .txt)
            allowed_exts = ('.py', '.js', '.ts', '.md', '.txt', '.tsx', '.jsx', '.css', '.html')
            ignore_dirs = ('node_modules', '.git', '__pycache__', 'dist', 'build', 'venv', '.env')

            def fetch_item(item):
                if item['type'] == 'blob':
                    if not any(ignored in item['path'] for ignored in ignore_dirs):
                        if item['path'].endswith(allowed_exts):
                            content = self.fetch_file_content(owner, repo, item['path'])
                            if content:
                                return {'path': item['path'], 'content': content}
                return None

            # Use ThreadPoolExecutor for parallel fetching
            with ThreadPoolExecutor(max_workers=10) as executor:
                futures = [executor.submit(fetch_item, item) for item in tree]
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        files_data.append(result)
            
            return files_data
        except Exception as e:
            st.error(f"Error fetching repo: {str(e)}")
            return []

    def _get_default_branch(self, owner: str, repo: str) -> str:
        url = f"{self.base_url}/{owner}/{repo}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json().get('default_branch', 'main')

    def fetch_file_content(self, owner: str, repo: str, file_path: str) -> Optional[str]:
        url = f"{self.base_url}/{owner}/{repo}/contents/{file_path}"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            content_encoded = response.json().get('content', '')
            try:
                return base64.b64decode(content_encoded).decode('utf-8')
            except:
                return None
        return None

def parse_github_url(url: str) -> Optional[tuple]:
    """
    Parses GitHub URL and returns (owner, repo).
    Example: https://github.com/owner/repo -> (owner, repo)
    """
    parts = url.rstrip('/').split('/')
    if len(parts) >= 5 and 'github.com' in parts[2]:
        return parts[3], parts[4]
    return None
