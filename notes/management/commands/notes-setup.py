from django.conf import settings
from django.core.management.base import BaseCommand
from qdrant_client.http.models import VectorParams

from notes.qdrant import get_qdrant_client


class Command(BaseCommand):
    help = "Initialize Qdrant collections"

    def handle(self, *args, **kwargs):
        config = settings.QDRANT["COLLECTIONS"]["NOTE_CHUNKS"]
        qdrant = get_qdrant_client()

        collections = { c.name for c in qdrant.get_collections().collections }
        if config["NAME"] not in collections:
            qdrant.create_collection(
                collection_name=config["NAME"],
                vectors_config=VectorParams(size=config["VECTOR_SIZE"], distance=config["DISTANCE"]),
            )

        self.stdout.write("Collection for notes ready")