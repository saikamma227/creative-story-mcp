"""
Creative Storyteller MCP Server
Connects to a local LM Studio server (http://localhost:1234/v1) and generates 
vivid, highly creative stories using specialized prompting and temperature settings.
"""

import httpx
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server named "Creative Storyteller"
mcp = FastMCP("Creative Storyteller")

# LM Studio Local API Endpoint
LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"

@mcp.tool()
async def write_creative_story(
    topic: str,
    genre: str = "Sci-Fi",
    tone: str = "Mysterious & Atmospheric",
    word_count: int = 400
) -> str:
    """
    Instructs the local LM Studio model to write a highly creative, immersive story.
    
    Args:
        topic: The central premise, character, or event of the story.
        genre: The literary genre (e.g., Fantasy, Cyberpunk, Mystery, Horror, Sci-Fi).
        tone: The emotional mood (e.g., Whimsical, Dark, Epic, Humorous).
        word_count: Approximate length of the story in words.
    """
    
    # System prompt engineered specifically for creative storytelling excellence
    system_prompt = (
        "You are a master fiction author and storyteller. "
        "Your task is to write captivating, highly imaginative stories with rich sensory details, "
        "dynamic character actions, vibrant imagery, and strong emotional resonance. "
        "Avoid generic cliches, robotic phrasing, or predictable endings."
    )
    
    user_prompt = f"""
    Write a {genre} story based on the following premise:
    
    Premise/Topic: {topic}
    Tone & Atmosphere: {tone}
    Target Length: Approximately {word_count} words.
    
    Focus on sensory descriptions (sights, sounds, feelings), crisp dialogue, and compelling pacing.
    Begin directly with the narrative without meta intro text.
    """
    
    # Payload formatted for OpenAI-compatible endpoint in LM Studio
    payload = {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.85,  # Higher temperature promotes creativity and novel phrasing
        "max_tokens": 1200,
        "stream": False
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(LM_STUDIO_URL, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                story = data["choices"][0]["message"]["content"]
                return story.strip()
            else:
                return f"Error from LM Studio (Status Code {response.status_code}): {response.text}"
                
    except httpx.ConnectError:
        return (
            "Error: Could not connect to LM Studio server at http://localhost:1234/v1. "
            "Please verify that LM Studio is open, a model is loaded, and the server is running."
        )
    except Exception as e:
        return f"An unexpected error occurred: {str(e)}"

if __name__ == "__main__":
    # Start the MCP server over standard input/output (stdio)
    mcp.run()
