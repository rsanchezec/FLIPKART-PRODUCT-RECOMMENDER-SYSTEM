import pandas as pd  # Importa la librería pandas para manejar datos en tablas (DataFrames).
from langchain_core.documents import Document  # Importa la clase Document de LangChain para representar textos con metadatos.

class DataConverter:  # Define una clase que encapsula la lógica de conversión.
    def __init__(self, file_path: str):  # Método constructor: recibe la ruta del archivo CSV como cadena.
        self.file_path = file_path  # Almacena la ruta del CSV en un atributo de instancia.

    def convert(self):  # Método que realiza la conversión del CSV a una lista de Document.
        df = pd.read_csv(self.file_path)[["product_title", "review"]]   # Lee el CSV a un DataFrame y selecciona solo las columnas 'product_title' y 'review'.

        docs = [  # Crea una lista por comprensión con un Document por cada fila del DataFrame.
            Document(  # Instancia un Document de LangChain...
                page_content=row['review'],  # ...poniendo el texto de la reseña como contenido principal del documento.
                metadata={"product_name": row["product_title"]}  # ...y guardando el nombre del producto como metadato 'product_name'.
            )
            for _, row in df.iterrows()  # Itera fila a fila sobre el DataFrame (retorna índice y fila; el índice no se usa).
        ]

        return docs  # Devuelve la lista de Document generados.


'''
             ┌───────────────────────────┐
             │       reviews.csv          │
             │───────────────────────────│
             │ product_title | review     │
             │ Laptop Lenovo | "Muy buena"│
             │ iPhone 15     | "Excelente"│
             │ TV Samsung    | "Increíble"│
             └───────────────────────────┘
                         │
                         ▼
        ┌───────────────────────────────────┐
        │   pd.read_csv(...) selecciona     │
        │   SOLO columnas:                  │
        │   ["product_title","review"]      │
        └───────────────────────────────────┘
                         │
                         ▼
        ┌───────────────────────────────────┐
        │  Iteración fila por fila (iterrows)│
        └───────────────────────────────────┘
                         │
                         ▼
 ┌───────────────────────────────────────────────────┐
 │   Para cada fila se crea un Document:              │
 │                                                   │
 │   Document(                                       │
 │     page_content = row["review"],                 │
 │     metadata = {"product_name": row["product_title"]}│
 │   )                                               │
 └───────────────────────────────────────────────────┘
                         │
                         ▼
       ┌───────────────────────────────────────────────┐
       │   Lista final de Document (docs):             │
       │                                               │
       │ [                                             │
       │   Document(                                   │
       │     page_content="Muy buena laptop, rápida...",│
       │     metadata={"product_name": "Laptop Lenovo"} │
       │   ),                                          │
       │   Document(                                   │
       │     page_content="Excelente cámara y...",      │
       │     metadata={"product_name": "iPhone 15"}     │
       │   ),                                          │
       │   Document(                                   │
       │     page_content="La calidad de imagen...",    │
       │     metadata={"product_name": "TV Samsung 55\""}│
       │   )                                           │
       │ ]                                             │
       └───────────────────────────────────────────────┘


'''