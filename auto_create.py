#!/usr/bin/env python3
"""
LM Studio Automated Story Creator & GitHub Sync Tool
Usage: python3 auto_create.py "Topic / Prompt" "optional_filename.txt"
"""

import sys
import os
import urllib.request
import json
import subprocess
import re

LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"
SCRATCHPAD_DIR = "/Users/sai/.lmstudio/scratchpads/k"
PROJECT_DIR = "/Users/sai/Desktop/creative-story-mcp"

def auto_generate(topic, filename=None, genre="Fiction", tone="Cinematic & Inspiring"):
    if not filename:
        safe_name = re.sub(r'[^a-zA-Z0-9]', '_', topic[:20]).lower().strip('_')
        filename = f"{safe_name}_story.txt"
    elif not filename.endswith('.txt'):
        filename = f"{filename}.txt"

    print(f"🤖 Querying LM Studio for topic: '{topic}'...")

    payload = {
        "messages": [
            {"role": "system", "content": "You are a master fiction author who writes captivating stories."},
            {"role": "user", "content": f"Write a {genre} story with a {tone} tone about: {topic}. Target length: ~400 words."}
        ],
        "temperature": 0.85,
        "max_tokens": 1200
    }

    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(LM_STUDIO_URL, data=data, headers={'Content-Type': 'application/json'})

    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            res = json.loads(response.read().decode('utf-8'))
            story = res['choices'][0]['message']['content'].strip()

            # 1. Save to LM Studio Scratchpad
            os.makedirs(SCRATCHPAD_DIR, exist_ok=True)
            scratchpad_path = os.path.join(SCRATCHPAD_DIR, filename)
            with open(scratchpad_path, "w", encoding="utf-8") as f:
                f.write(story)
            print(f"📁 Saved to LM Studio Scratchpad: {scratchpad_path}")

            # 2. Save to Project Workspace
            workspace_path = os.path.join(PROJECT_DIR, filename)
            with open(workspace_path, "w", encoding="utf-8") as f:
                f.write(story)
            print(f"📄 Saved to Project Workspace: {workspace_path}")

            # 3. Commit and push to GitHub
            try:
                subprocess.run(["git", "add", filename], cwd=PROJECT_DIR, check=True)
                subprocess.run(["git", "commit", "-m", f"Auto-created story: {filename}"], cwd=PROJECT_DIR, check=True)
                subprocess.run(["git", "push"], cwd=PROJECT_DIR, check=True)
                print(f"🚀 Pushed to GitHub: https://github.com/saikamma227/creative-story-mcp/blob/main/{filename}")
            except Exception as e:
                print(f"⚠️ Git push notice: {e}")

            print("\n--- STORY PREVIEW ---")
            print(story[:300] + "...\n")
            return story

    except Exception as e:
        print(f"❌ Error connecting to LM Studio: {e}")
        return None

if __name__ == "__main__":
    if len(sys.argv) > 1:
        topic_arg = sys.argv[1]
        file_arg = sys.argv[2] if len(sys.argv) > 2 else None
        auto_generate(topic_arg, file_arg)
    else:
        print("Usage: python3 auto_create.py \"Topic or Prompt\" \"optional_filename.txt\"")
