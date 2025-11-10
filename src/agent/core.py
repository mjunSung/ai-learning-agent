# -*- coding: utf-8 -*-
"""
Learning Agent Core

AI Agent that uses OpenAI Function Calling to interact with MCP tools.
"""

import json
from typing import List, Dict, Any, Optional
from openai import OpenAI
from config.settings import settings
from src.mcp.manager import MCPManager
from src.storage.database import DatabaseManager
from src.storage.vector_store import VectorStore


class LearningAgent:
    """
    AI Learning Agent

    Uses OpenAI GPT with Function Calling to:
    - Search and recommend YouTube videos
    - Extract transcripts
    - Create structured notes in Notion
    - Store embeddings for semantic search
    """

    def __init__(
        self,
        mcp_manager: Optional[MCPManager] = None,
        db_manager: Optional[DatabaseManager] = None,
        vector_store: Optional[VectorStore] = None
    ):
        """
        Initialize LearningAgent

        Args:
            mcp_manager: MCP client manager
            db_manager: Database manager
            vector_store: Vector store for embeddings
        """
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.mcp_manager = mcp_manager or MCPManager()
        self.db_manager = db_manager or DatabaseManager()
        self.vector_store = vector_store or VectorStore()

        # Conversation history
        self.messages: List[Dict[str, Any]] = []

        print("LearningAgent initialized")

    def start(self) -> None:
        """Start all MCP servers"""
        self.mcp_manager.start_all()

    def stop(self) -> None:
        """Stop all MCP servers"""
        self.mcp_manager.stop_all()

    def _get_system_prompt(self) -> str:
        """
        Get system prompt for the agent

        Returns:
            System prompt string
        """
        return """You are an AI Learning Assistant that helps users learn new topics efficiently.

Your capabilities:
1. Search and recommend YouTube videos on any topic
2. Extract video transcripts for detailed analysis
3. Create structured learning notes in Notion
4. Store and retrieve learning content semantically

Your workflow:
1. When user asks to learn a topic:
   - Search for relevant YouTube videos
   - Recommend top 3 videos based on views and relevance
   - Extract transcript from chosen video
   - Summarize key points
   - Create a structured note in Notion with:
     * Topic overview
     * Key concepts
     * Examples
     * Practice recommendations
   - Schedule reviews based on Ebbinghaus forgetting curve

2. When user asks a question:
   - Search previous learning notes
   - Provide relevant information
   - Suggest related topics

Always be concise, structured, and educational. Use Korean when responding to Korean queries."""

    def chat(
        self,
        user_message: str,
        max_iterations: int = 10
    ) -> str:
        """
        Chat with the agent (with function calling loop)

        Args:
            user_message: User's message
            max_iterations: Maximum function calling iterations

        Returns:
            Agent's final response
        """
        # Add user message
        self.messages.append({
            "role": "user",
            "content": user_message
        })

        # Get available tools
        tools = self.mcp_manager.get_available_tools()

        # Add YouTube search tool
        tools.append({
            "type": "function",
            "function": {
                "name": "search_youtube_videos",
                "description": "Search YouTube for educational videos on a topic. Returns video details including title, channel, views, and video ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query (e.g., 'Python decorators tutorial')"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of results (default: 5)",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            }
        })

        # Function calling loop
        for iteration in range(max_iterations):
            # Call OpenAI API
            response = self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    *self.messages
                ],
                tools=tools,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

            # If no tool calls, return final response
            if not assistant_message.tool_calls:
                final_response = assistant_message.content
                self.messages.append({
                    "role": "assistant",
                    "content": final_response
                })
                return final_response

            # Add assistant message with tool calls
            self.messages.append({
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message.tool_calls
                ]
            })

            # Execute tool calls
            for tool_call in assistant_message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                print(f"  Calling: {function_name}({function_args})")

                # Execute function
                try:
                    if function_name == "search_youtube_videos":
                        result = self._search_youtube(
                            query=function_args.get("query"),
                            max_results=function_args.get("max_results", 5)
                        )
                    else:
                        # Use MCP manager for other tools
                        result = self.mcp_manager.execute_tool(
                            tool_name=function_name,
                            arguments=function_args
                        )

                    result_str = json.dumps(result, ensure_ascii=False)
                except Exception as e:
                    result_str = f"Error: {str(e)}"

                # Add tool response
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result_str
                })

        # Max iterations reached
        return "I apologize, but I've reached the maximum number of steps. Please try rephrasing your request."

    def _search_youtube(
        self,
        query: str,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search YouTube videos

        Args:
            query: Search query
            max_results: Maximum number of results

        Returns:
            List of video information
        """
        try:
            from googleapiclient.discovery import build

            youtube = build('youtube', 'v3', developerKey=settings.YOUTUBE_API_KEY)

            search_response = youtube.search().list(
                q=query,
                part='id,snippet',
                maxResults=max_results,
                type='video',
                order='relevance'
            ).execute()

            videos = []
            for item in search_response.get('items', []):
                video_id = item['id']['videoId']

                # Get video statistics
                video_response = youtube.videos().list(
                    id=video_id,
                    part='statistics,contentDetails'
                ).execute()

                if video_response['items']:
                    stats = video_response['items'][0]['statistics']
                    duration = video_response['items'][0]['contentDetails']['duration']

                    videos.append({
                        'video_id': video_id,
                        'title': item['snippet']['title'],
                        'channel': item['snippet']['channelTitle'],
                        'description': item['snippet']['description'][:200],
                        'views': int(stats.get('viewCount', 0)),
                        'likes': int(stats.get('likeCount', 0)),
                        'duration': duration,
                        'url': f"https://www.youtube.com/watch?v={video_id}"
                    })

            return videos

        except Exception as e:
            print(f"YouTube search error: {e}")
            return []

    def clear_history(self) -> None:
        """Clear conversation history"""
        self.messages = []
        print("Conversation history cleared")

    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()


if __name__ == "__main__":
    """Test code"""
    print("\n" + "="*60)
    print("Learning Agent Test")
    print("="*60 + "\n")

    with LearningAgent() as agent:
        # Test conversation
        print("User: Tell me about Python decorators")
        response = agent.chat("Tell me about Python decorators and find a good tutorial video")
        print(f"\nAgent: {response}\n")

        # Test tool calling
        print("\nUser: Search for React hooks tutorials")
        response = agent.chat("Search YouTube for React hooks tutorials and show me top 3")
        print(f"\nAgent: {response}\n")

    print("Test completed!")
