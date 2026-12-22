from django.conf import settings

from qdrant_client import QdrantClient, models


class QdrantService:

    def __init__(self):

        self.client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            timeout=30,
            cloud_inference=True
        )

        self.collection_name = settings.QDRANT_COLLECTION_NAME

    def test_connection(self):

        try:
            collections = self.client.get_collections()

            return {
                "success": True,
                "message": "Qdrant connection successful.",
                "collections": [
                    collection.name
                    for collection in collections.collections
                ]
            }

        except Exception as error:

            return {
                "success": False,
                "message": "Qdrant connection failed.",
                "error": str(error)
            }

    def create_payload_indexes(self):

        try:
            indexes = [
                ("is_active", models.PayloadSchemaType.BOOL),
                ("category_id", models.PayloadSchemaType.INTEGER),
                ("brand", models.PayloadSchemaType.KEYWORD),
                ("is_featured", models.PayloadSchemaType.BOOL),
            ]

            for field_name, field_schema in indexes:
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name=field_name,
                    field_schema=field_schema,
                    wait=True
                )

            return {
                "success": True,
                "message": "Payload indexes created successfully."
            }

        except Exception as error:

            return {
                "success": False,
                "message": "Payload index creation failed.",
                "error": str(error)
            }

    def create_collection(self):

        try:
            if self.client.collection_exists(
                collection_name=self.collection_name
            ):

                return {
                    "success": True,
                    "message": "Collection already exists.",
                    "collection": self.collection_name
                }

            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=settings.QDRANT_VECTOR_SIZE,
                    distance=models.Distance.COSINE
                )
            )

            return {
                "success": True,
                "message": "Collection created successfully.",
                "collection": self.collection_name
            }

        except Exception as error:

            return {
                "success": False,
                "message": "Collection creation failed.",
                "error": str(error)
            }


qdrant_service = QdrantService()
