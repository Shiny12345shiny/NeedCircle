
import os
import uuid
from urllib.parse import quote

import requests


BUCKET_NAME = "needcircle-evidence"


def get_supabase_headers():
    secret_key = os.getenv("SUPABASE_SECRET_KEY")

    if not secret_key:
        raise Exception("SUPABASE_SECRET_KEY is missing")

    return {
        "apikey": secret_key,
        "Authorization": f"Bearer {secret_key}",
    }


def upload_image_to_supabase(image):
    supabase_url = os.getenv("SUPABASE_URL")

    if not supabase_url:
        raise Exception("SUPABASE_URL is missing")

    extension = os.path.splitext(image.name)[1].lower()
    file_path = f"evidence/{uuid.uuid4().hex}{extension}"

    image.seek(0)

    url = (
        f"{supabase_url.rstrip('/')}/storage/v1/object/"
        f"{BUCKET_NAME}/{quote(file_path, safe='/')}"
    )

    response = requests.post(
        url,
        headers={
            **get_supabase_headers(),
            "Content-Type": image.content_type or "application/octet-stream",
        },
        data=image.read(),
        timeout=30,
    )

    if not response.ok:
        raise Exception(f"Supabase upload failed: {response.text}")

    return file_path


def get_supabase_image_url(file_path):
    if not file_path:
        return None

    supabase_url = os.getenv("SUPABASE_URL")

    url = (
        f"{supabase_url.rstrip('/')}/storage/v1/object/sign/"
        f"{BUCKET_NAME}/{quote(file_path, safe='/')}"
    )

    response = requests.post(
        url,
        headers=get_supabase_headers(),
        json={"expiresIn": 3600},
        timeout=30,
    )

    if not response.ok:
        raise Exception(f"Could not create image URL: {response.text}")

    signed_url = response.json()["signedURL"]

    return f"{supabase_url.rstrip('/')}/storage/v1{signed_url}"
