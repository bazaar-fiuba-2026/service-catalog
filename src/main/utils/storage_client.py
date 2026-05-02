import os
from supabase import create_client, Client


def get_storage_client() -> Client:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    return create_client(url, key)


def upload_image(file_bytes: bytes, filename: str, content_type: str) -> str:
    client = get_storage_client()
    bucket = os.getenv("SUPABASE_BUCKET", "product-images")
    path = f"products/{filename}"
    client.storage.from_(bucket).upload(
        path=path,
        file=file_bytes,
        file_options={"content-type": content_type, "upsert": "true"},
    )
    return client.storage.from_(bucket).get_public_url(path)
