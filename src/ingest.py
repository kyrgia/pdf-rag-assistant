import time
from src.openai_client import client


def create_vector_store(name: str):
    """
    Create a new vector store in OpenAI.
    """
    vector_store = client.vector_stores.create(name=name)
    return vector_store


def upload_file(file_path: str):
    """
    Upload a local file to OpenAI.
    """
    with open(file_path, "rb") as f:
        uploaded_file = client.files.create(
            file=f,
            purpose="assistants"
        )
    return uploaded_file


def add_file_to_vector_store(vector_store_id: str, file_id: str):
    """
    Attach an uploaded file to a vector store.
    """
    vector_store_file = client.vector_stores.files.create(
        vector_store_id=vector_store_id,
        file_id=file_id
    )
    return vector_store_file


def wait_for_vector_store_ready(vector_store_id: str, timeout: int = 300, interval: int = 2):
    """
    Wait until the vector store is ready to be used.
    """
    start_time = time.time()

    while True:
        vector_store = client.vector_stores.retrieve(vector_store_id)

        if vector_store.status == "completed":
            return vector_store

        if time.time() - start_time > timeout:
            raise TimeoutError("Vector store processing took too long.")

        time.sleep(interval)