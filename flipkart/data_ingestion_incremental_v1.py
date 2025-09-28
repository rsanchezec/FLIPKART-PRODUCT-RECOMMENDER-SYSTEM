import hashlib  # Hash rápido/estable (MD5) para generar IDs determinísticos
from typing import List, Tuple, Dict  # Tipado para mayor claridad
from langchain_astradb import AstraDBVectorStore  # Vector store en Astra DB
from langchain_huggingface import HuggingFaceEndpointEmbeddings  # Embeddings (HuggingFace Inference)
from langchain_core.documents import Document  # Estructura de documento de LangChain
from flipkart.data_converter import DataConverter  # Convierte CSV -> List[Document]
from flipkart.config import Config  # Configs (endpoint/token/namespace/modelo)


class DataIngestorIncremental:
    """
    Ingesta incremental idempotente SIN borrar colección.
    Evitamos duplicados usando ids=doc_hash al insertar:
      - Si el ID ya existe, el backend lo omite o hace upsert (según implementación).
      - No necesitamos traer todos los documentos para comparar.
    """

    def __init__(
        self,
        collection_name: str = "flipkart_database",  # Puedes cambiar la colección aquí
        small_batch_size: int = 128,                 # Tamaño de lote para reintentos finos
    ):
        # Crea el motor de embeddings a partir de tu configuración
        self.embedding = HuggingFaceEndpointEmbeddings(model=Config.EMBEDDING_MODEL)

        # Inicializa el vector store apuntando a tu Astra DB/Keyspace/Colección
        self.vstore = AstraDBVectorStore(
            embedding=self.embedding,
            collection_name=collection_name,
            api_endpoint=Config.ASTRA_DB_API_ENDPOINT,
            token=Config.ASTRA_DB_APPLICATION_TOKEN,
            namespace=Config.ASTRA_DB_KEYSPACE,
        )

        # Guarda parámetros útiles para reintentos por lotes pequeños
        self.small_batch_size = small_batch_size

        # Nombre de la colección (solo para reportes)
        self.collection_name = collection_name

    # ---------------------------
    # Utilidades: hashing & normalización
    # ---------------------------

    def _normalize(self, s: str) -> str:
        """Normaliza texto para hacer la firma más robusta (casing/espacios)."""
        if not s:
            return ""
        return " ".join(s.strip().lower().split())

    def _doc_hash(self, doc: Document) -> str:
        """
        Genera un hash determinístico del documento.
        Dado tu DataConverter: page_content = review, metadata['product_name'] = product_title.
        """
        # Extrae campos relevantes y normaliza
        content = self._normalize(doc.page_content or "")
        product_name = self._normalize(str((doc.metadata or {}).get("product_name", "")))

        # Firma estable: orden/campos fijos
        signature = f"content={content}|product_name={product_name}"

        # MD5 es suficiente para deduplicación interna (rápido y compacto)
        return hashlib.md5(signature.encode("utf-8")).hexdigest()

    def _attach_hash(self, doc: Document, h: str) -> Document:
        """Añade el hash al metadata para trazabilidad/auditoría."""
        md = dict(doc.metadata or {})
        md["doc_hash"] = h
        return Document(page_content=doc.page_content, metadata=md)

    # ---------------------------
    # Ingesta incremental (idempotente por ID)
    # ---------------------------

    def ingest_incremental(
        self, file_path: str = "data/flipkart_product_review.csv"
    ) -> Dict[str, int]:
        """
        Lee el CSV, genera doc_hash por documento y hace add_documents(ids=doc_hash).
        - No borra colección.
        - Evita duplicados sin 'listar todo'.
        Retorna contadores: {'attempted', 'inserted', 'skipped_or_updated'}.
        """
        print("Iniciando ingesta incremental (sin borrar colección)...")

        # 1) CSV -> List[Document] (tu DataConverter usa columnas product_title/review)  ← ver archivo citado
        docs = DataConverter(file_path).convert()
        print(f"Documentos leídos del CSV: {len(docs)}")

        if not docs:
            print("ℹ️ CSV vacío. No hay nada que insertar.")
            return {"attempted": 0, "inserted": 0, "skipped_or_updated": 0}

        # 2) Prepara documentos con IDs determinísticos (doc_hash) y anexa el hash al metadata
        prepared_docs: List[Document] = []
        prepared_ids: List[str] = []
        for d in docs:
            h = self._doc_hash(d)
            prepared_docs.append(self._attach_hash(d, h))
            prepared_ids.append(h)

        # 3) Inserción idempotente
        attempted = len(prepared_docs)
        inserted = 0
        skipped_or_updated = 0

        try:
            # Camino feliz: insertar en un solo batch (mucho más rápido).
            # Dependiendo del backend, los IDs existentes se omiten o se actualizan (upsert).
            self.vstore.add_documents(prepared_docs, ids=prepared_ids)
            # No todos los backends retornan métricas por registro; estimamos:
            inserted = attempted
            print(f"✅ Insertados/Procesados: {attempted} (idempotente por ID).")
        except Exception as e:
            # Si el batch falla (p.ej., por conflicto/limit), reintentamos en lotes pequeños.
            print(f"⚠️ Inserción masiva falló, reintentando por lotes pequeños: {e}")
            inserted, skipped_or_updated = self._insert_in_small_batches(prepared_docs, prepared_ids)

        return {
            "attempted": attempted,
            "inserted": inserted,
            "skipped_or_updated": skipped_or_updated,
        }

    def _insert_in_small_batches(
        self, docs: List[Document], ids: List[str]
    ) -> Tuple[int, int]:
        """
        Reintento por lotes pequeños y, si es necesario, documento por documento para
        tolerar duplicados/errores y obtener contadores más realistas.
        """
        total_inserted = 0
        total_skipped_or_updated = 0

        for i in range(0, len(docs), self.small_batch_size):
            chunk_docs = docs[i : i + self.small_batch_size]
            chunk_ids = ids[i : i + self.small_batch_size]
            try:
                self.vstore.add_documents(chunk_docs, ids=chunk_ids)
                total_inserted += len(chunk_docs)
            except Exception as e:
                print(f"  ↳ Lote {i}-{i+len(chunk_docs)} falló: {e}. Probando 1x1...")
                # Inserta documento por documento para separar problemáticos (p.ej., duplicados estrictos)
                for d, _id in zip(chunk_docs, chunk_ids):
                    try:
                        self.vstore.add_documents([d], ids=[_id])
                        total_inserted += 1
                    except Exception as ee:
                        # Lo marcamos como omitido/actualizado. Muchos backends hacen upsert.
                        total_skipped_or_updated += 1
                        print(f"    · ID {_id} omitido/actualizado: {ee}")

        return total_inserted, total_skipped_or_updated

    # ---------------------------
    # Métricas ligeras
    # ---------------------------

    def get_last_attempt_stats(self, attempted: int, inserted: int, skipped_or_updated: int) -> Dict[str, int]:
        """
        Helper opcional para exponer las métricas de la última ejecución de ingesta.
        (No recorre la colección; solo devuelve lo pasado).
        """
        return {
            "collection_name": self.collection_name,
            "attempted": attempted,
            "inserted": inserted,
            "skipped_or_updated": skipped_or_updated,
        }
