def get_response_text(response):
    if hasattr(response, "output_text") and response.output_text:
        return response.output_text

    return str(response)