from langfuse import get_client
from langfuse.langchain import CallbackHandler

langfuse = get_client()

print("Langfuse auth:", langfuse.auth_check())

langfuse_handler = CallbackHandler()