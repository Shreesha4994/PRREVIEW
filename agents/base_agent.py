"""Base agent class using Google Vertex AI."""

import vertexai
from vertexai.generative_models import GenerativeModel, ChatSession
from typing import Optional, Dict, Any, List
from config.gcp_config import config


class BaseAgent:
    """Base class for all agents using Vertex AI."""
    
    def __init__(self, role: str, instructions: str):
        """
        Initialize the base agent.
        
        Args:
            role: Agent role (e.g., "analyzer", "remediator", "validator")
            instructions: System instructions for the agent
        """
        self.role = role
        self.instructions = instructions
        self.model = None
        self.chat_session: Optional[ChatSession] = None
        
        # Initialize Vertex AI
        self._initialize_vertex_ai()
    
    def _initialize_vertex_ai(self):
        """Initialize Vertex AI with project configuration."""
        try:
            vertexai.init(
                project=config.project_id,
                location=config.vertex_ai_location
            )
            
            # Create generative model
            self.model = GenerativeModel(
                config.vertex_ai_model,
                system_instruction=self.instructions
            )
            
            print(f"✓ {self.role.capitalize()} Agent initialized with Vertex AI")
            
        except Exception as e:
            print(f"✗ Failed to initialize Vertex AI for {self.role}: {e}")
            raise
    
    def start_chat(self) -> ChatSession:
        """Start a new chat session."""
        if not self.model:
            raise RuntimeError("Model not initialized")
        
        self.chat_session = self.model.start_chat()
        return self.chat_session
    
    def send_message(self, message: str) -> str:
        """
        Send a message to the agent.
        
        Args:
            message: Message to send
            
        Returns:
            Agent's response
        """
        if not self.chat_session:
            self.start_chat()
        
        try:
            response = self.chat_session.send_message(
                message,
                generation_config={
                    "temperature": config.temperature,
                    "max_output_tokens": config.max_output_tokens,
                }
            )
            return response.text
        except Exception as e:
            print(f"Error sending message to {self.role}: {e}")
            raise
    
    def generate_content(self, prompt: str) -> str:
        """
        Generate content without chat history.
        
        Args:
            prompt: Prompt for generation
            
        Returns:
            Generated content
        """
        if not self.model:
            raise RuntimeError("Model not initialized")
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": config.temperature,
                    "max_output_tokens": config.max_output_tokens,
                }
            )
            return response.text
        except Exception as e:
            print(f"Error generating content with {self.role}: {e}")
            raise
    
    def reset_chat(self):
        """Reset the chat session."""
        self.chat_session = None