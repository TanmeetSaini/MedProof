import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

class LLMProvider:
    def ask(self, prompt):
        raise NotImplementedError

class GroqProvider(LLMProvider):
    def __init__(self, model="openai/gpt-oss-120b"):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not set")
        self.client = Groq(api_key=api_key)
        self.model = model

    def ask(self, prompt):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        return response.choices[0].message.content

# for tests, no real api call
class FakeLLMProvider(LLMProvider):
    def __init__(self, answer="fake answer"):
        self.answer = answer
    def ask(self, prompt):
        return self.answer