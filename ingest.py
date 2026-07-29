# Main Purpose of the File is 
# Load File ---> split the file into chunks ---> create embeddings for each chunk ---> store the embeddings in a vector database (Qdrant)

import os
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

load_dotenv()

def ingest_code_file(file_path: str):
    print(f"\n Loading file: {file_path}")

    # Load the File
    loader = TextLoader(file_path, encoding='utf-8')
    documents = loader.load()
    print(f"Loaded {len(documents)} document")

    # Split the loaded document into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,    # 500 characters in each chunk
        chunk_overlap=50,  # overlapping of 50 characters btw chunks
        separators= ["\n\nfunction ", "\n\nasync ", "\n\nconst ", "\n\n", "\n", " ", ""]
    )
    
    chunks = splitter.split_documents(documents)
    print(f"split into {len(chunks)} chunks")

    # chunk example output
    print(f"\n First chunk preview:")
    if chunks:
       print(chunks[0].page_content[:200])
    print("...")

    # Embedding the chunks so Load the Embedding Model
    print(f"\n Loading Embedding Model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"  # 384 dimensions, free, fast and download automatically
    )

    print(f"\n Embedding model loaded")

    # Setup of Quadrant (A vector Database)

    print(f"\n connecting to Quadrant...")
    client = QdrantClient(url=os.getenv("QDRANT_URL"))

    collection_name = str(os.getenv("COLLECTION_NAME"))

    existing = [c.name for c in client.get_collections().collections]

    if collection_name in existing:
        client.delete_collection(collection_name)
    
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams( 
            size=384,                 # 384 dimensions
            distance=Distance.COSINE  # cosine similarity
        )
    )

    print(f"Collection created: {collection_name}")

    # Embed and store in vector database
    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=collection_name,
        embedding=embeddings
    )

    vectorstore.add_documents(chunks)
    print(f"{len(chunks)} chunks stored in Qdrant")

    count = client.count(collection_name=collection_name, exact=True)
    print(f"verified: {count.count} vectors in database")

    print(f"\n Ingestion complete!!")
    return len(chunks)

if __name__ == "__main__":
    ingest_code_file("executor.js")