from pathlib import Path
from typing import Optional
import uuid

import httpx

from app.core.config import settings


def save_local_file(content: bytes, subdir: str, original_filename: str) -> tuple[str, str]:
    """Salva arquivo localmente em C:\\BancoDeDadosEscola\\uploads\\<subdir> e retorna (caminho_relativo, caminho_absoluto)."""
    settings.ensure_directories()
    target_dir = settings.uploads_dir / subdir
    target_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(original_filename).suffix
    safe_name = f"{uuid.uuid4().hex}{ext}"
    full_path = target_dir / safe_name
    full_path.write_bytes(content)

    rel_path = f"{subdir}/{safe_name}".replace("\\", "/")
    return rel_path, str(full_path)


def sync_to_supabase_storage(content: bytes, remote_path: str, content_type: Optional[str] = None) -> Optional[str]:
    """Envia cópia para o Supabase Storage quando SUPABASE_URL e SUPABASE_KEY estiverem configurados."""
    if not settings.supabase_enabled:
        return None
    url = f"{settings.SUPABASE_URL.rstrip('/')}/storage/v1/object/{settings.SUPABASE_BUCKET}/{remote_path.lstrip('/')}"
    headers = {
        "Authorization": f"Bearer {settings.SUPABASE_KEY}",
        "apikey": settings.SUPABASE_KEY,
        "Content-Type": content_type or "application/octet-stream",
        "x-upsert": "true",
    }
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(url, headers=headers, content=content)
            if resp.status_code in (200, 201):
                return url
    except Exception:
        return None
    return None
