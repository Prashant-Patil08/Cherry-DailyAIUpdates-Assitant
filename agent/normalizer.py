from datetime import datetime

def normalize_item(
    source,
    title,
    url,
    content=""
):

    return {
        "source": source,
        "title": title,
        "url": url,
        "content": content,
        "timestamp": datetime.utcnow().isoformat()
    }