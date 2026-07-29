# Take up the question and find the semantically similar vectors from the vector Database and return the answer to the user
# Then give those chunks vector to LLM ---> Answer
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_groq import ChatGroq
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from qdrant_client import QdrantClient

load_dotenv()

def setup_qa_chain(): 

    # Load the Embedding model
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",  # 384 dimensions, free, fast and download automatically
        model_kwargs={"local_files_only": True}
    )

    # Connect to Quadrant
    client = QdrantClient(url=os.getenv("QDRANT_URL"))

    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=str(os.getenv("COLLECTION_NAME")),
        embedding=embeddings
    )
    
    # Setup retriever 
    # K=3 means (Top K relevant chunks are retrieved which are semantically similar);

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )

    # Setup LLM
    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.1-8b-instant", # type: ignore
        temperature=0.1    # low = focused answers and deterministic
    )

    # Custom Prompt
    prompt_template = """You are a code expert assistant. Answer the question based ONLY on provided code context.
                        Be specific and technical. If the answer is not in the context, say "This information is not
                        in the provided code."
                        
                        Context from code: {context}

                        Question: {question}

                        Answer:"""
    
    prompt = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )

    # Create a QA chain
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": prompt},
        return_source_documents = True
    )
    
    return qa_chain

def ask_question(qa_chain, question: str):
    print(f"\n Question: {question}")
    print(" Searching Code...")

    result = qa_chain.invoke({"query" : question})

    print("\n Answer:")
    print(result["result"])

    print(f"\n Retrieved from these chunks:")
    for i, doc in enumerate(result["source_documents"]):
        print(f"\nChunk {i+1}:")
        print(doc.page_content[:150] + "...")

    return result["result"]

if __name__ == "__main__":
    print("Setting up QA chain...")
    qa_chain = setup_qa_chain()
    print("Ready \n")
    
    # Testing Questions
    
    questions = [
        "What does the executeCode function do?",
        "What security limits are applied to Docker containers?",
        "How does the timeout mechanism work?",
        "What languages are supported?",
        "How is the output captured from Docker container?"
    ]

    for question in questions:
        ask_question(qa_chain, question)
        print("\n" + "─"*50)


