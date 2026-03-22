from src.openai_client import client
from src.prompts import SYSTEM_PROMPT
from src.config import MODEL_NAME


def ask_question(question: str, vector_store_id: str):
    response = client.responses.create(
        model=MODEL_NAME,
        input=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": question
            }
        ],
        tools=[
            {
                "type": "file_search",
                "vector_store_ids": [vector_store_id]
            }
        ]
    )

    return response


def search_evidence(question: str, vector_store_id: str, max_results: int = 3):
    results = client.vector_stores.search(
        vector_store_id=vector_store_id,
        query=question,
        max_num_results=max_results
    )
    return results