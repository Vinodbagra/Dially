import os
from ollama import Client

server_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
model_name = os.getenv("MODEL_NAME", "llama3.2")


class Agent:
    def __init__(self, name: str, agent_prompt: str, model: str = None) -> None:
        self.name = name
        self.model = Client(host=server_url)
        self.messages = [{"role": "system", "content": agent_prompt}]
        self.model_name = model or model_name

    def generate_reply(self, user_message: str) -> str:
        """
        Generate a reply to a user's message.

        Args:
            user_message (str): The user's message.

        Returns:
            str: The generated reply from the model.
        """
        self.messages.append({"role": "user", "content": user_message})
        output = self.model.chat(model=self.model_name, messages=self.messages)
        reply = output["message"]["content"]
        self.messages.append({"role": "assistant", "content": reply})
        return reply