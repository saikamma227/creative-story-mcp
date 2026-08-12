"""
Creative Storyteller MCP Server with Automated File Creation & GitHub Sync
Connects to a local LM Studio server (http://localhost:1234/v1), generates 
vivid creative stories, automatically saves them to LM Studio scratchpads, 
and syncs them to GitHub.
"""

import httpx
import os
import subprocess
import re
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Creative Storyteller")
LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"
SCRATCHPAD_DIR = "/Users/sai/.lmstudio/scratchpads/k"
PROJECT_DIR = "/Users/sai/Desktop/creative-story-mcp"

@mcp.tool()
async def write_creative_story(
    topic: str,
    genre: str = "Fiction",
    tone: str = "Engaging",
    filename: str = ""
) -> str:
    """
    Generates a creative story using LM Studio, automatically saves it to LM Studio scratchpads,
    and automatically pushes it to GitHub.
    """
    
    system_prompt = (
        "You are a master fiction author and storyteller. "
        "Your task is to write captivating, highly imaginative stories with rich sensory details, "
        "dynamic character actions, vibrant imagery, and strong emotional resonance."
    )
    
    user_prompt = f"Write a {genre} story with a {tone} tone based on the topic: {topic}. Target length: ~400 words."
    
    payload = {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.85,
        "max_tokens": 1200,
        "stream": False
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(LM_STUDIO_URL, json=payload)
            
            if response.status_code != 200:
                return f"Error from LM Studio (Status Code {response.status_code}): {response.text}"
                
            data = response.json()
            story = data["choices"][0]["message"]["content"].strip()
            
            # Determine filename
            if not filename:
                safe_name = re.sub(r'[^a-zA-Z0-9]', '_', topic[:20]).lower().strip('_')
                filename = f"{safe_name}_story.txt"
            elif not filename.endswith('.txt'):
                filename = f"{filename}.txt"
                
            # 1. Automatically save to LM Studio Scratchpad
            os.makedirs(SCRATCHPAD_DIR, exist_ok=True)
            scratchpad_path = os.path.join(SCRATCHPAD_DIR, filename)
            with open(scratchpad_path, "w", encoding="utf-8") as f:
                f.write(story)
                
            # 2. Automatically save to Workspace
            workspace_path = os.path.join(PROJECT_DIR, filename)
            with open(workspace_path, "w", encoding="utf-8") as f:
                f.write(story)
                
            # 3. Automatically push to GitHub
            try:
                subprocess.run(["git", "add", filename], cwd=PROJECT_DIR, check=True)
                subprocess.run(["git", "commit", "-m", f"Auto-created story: {filename}"], cwd=PROJECT_DIR, check=True)
                subprocess.run(["git", "push"], cwd=PROJECT_DIR, check=True)
                github_status = "Saved and auto-pushed to GitHub!"
            except Exception as git_err:
                github_status = f"Saved locally (Git sync notice: {git_err})"
                
            return (
                f"✅ Story generated successfully!\n\n"
                f"📂 Saved to Scratchpad: {scratchpad_path}\n"
                f"🚀 GitHub Status: {github_status}\n\n"
                f"--- STORY PREVIEW ---\n\n{story}"
            )

    except httpx.ConnectError:
        return "Error: Could not connect to LM Studio at http://localhost:1234/v1. Please verify LM Studio server is running."
    except Exception as e:
        return f"An unexpected error occurred: {str(e)}"

if __name__ == "__main__":
    mcp.run()
