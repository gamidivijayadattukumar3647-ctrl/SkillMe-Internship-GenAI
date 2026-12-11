import chromadb
from dotenv import load_dotenv
from langchain_text_splitters import CharacterTextSplitter
from openai import AuthenticationError, OpenAI
import os
print("Hi")
from pathlib import Path
folder=Path("files")
docs=[]
chunks=[]
for file_path in folder.glob("*.txt"):
    txt=file_path.read_text(encoding="utf-8")
    docs.append({"source":file_path.name,"content":txt})
    
def create_chunks(txt):
    txt_splitter = CharacterTextSplitter(
        chunk_size = 500,
        chunk_overlap = 50,
        separator = ""
        )
    chunks.extend(txt_splitter.split_text(txt))
for doc in docs:
      create_chunks(doc["content"])
print("Total Chunks:",len(chunks))
ids=[]
documents=[]
metadatas=[]
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name = "RAG_Collection",get_or_create = True)
for i,chunks in enumerate(chunks):
    ids.append(f"chunk_{i+1}")
    documents.append(chunks)
    metadatas.append({"source":f"docs[{i}]"})
collection.add(
    documents = documents,
    ids = ids,
    metadatas = metadatas,
)
print("Collection is added to ChromaDB")
def retrieve(query:str,n_results=5):
     results = collection.query(
          query_texts = query,
          n_results = n_results,
     )
     return results["documents"][0],results["metadatas"][0]
chunks,source=retrieve("Explain Embedding ",3)
for i in range(len(chunks)):
    print(f"Chunk {i+1} : {chunks[i]}")
    print(f"Source {i+1} : {source[i]}")

def ask_llm(question, n_results=5, verbose=True):
    retrieved_chunks, retrieved_metadatas = retrieve(question, n_results)
    if verbose:
        print("="*60)
        print(f"Question:{question}")
        print("="*60)
        print(f"Retrieved {len(retrieved_chunks)} chunks from the collection:")
        print("="*60)
        for i, (chunk_text, metadata) in enumerate(zip(retrieved_chunks, retrieved_metadatas)):
            print(f"chunk_{i}")
            print(f"Sources:{metadata}  {chunk_text[:80]}")
        print("_"*60)

  # Join chunks to form the context for the LLM
    context = "\n\n".join(retrieved_chunks)

  # Prepare messages for the LLM
    messages=[
     { "role":"system",
      "content":(
              "You are a helpful agent providing content from provided files. "
              "Note: You should provide answers from the documents which I have provided. "
              "Provide content in 5-6 lines. "
              "If related information is not present for query then tell that I don't know the answer . "
              "Do not make up information or assume anything. Strictly answer only from the provided context."
              "Extract the Answers From Tables and Graphs also when there is a need"
             )},
      {"role":"user",
      "content":f"Context:\n{context} \n\n Question:{question}"}

  ]
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
            )
        
    try:
        response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages,
        temperature=0.3,
            )
    except AuthenticationError:
        print("Error: Authentication failed (HTTP 401).")
        print("Your Groq API key is missing, invalid, expired, or revoked.")
        print("Create a new key and set GROQ_API_KEY again.")
        return
    answer = response.choices[0].message.content
    print("--"*60)
    print(f"Answer:{answer}")
print("RAG SYSTEM IS CREATED SUCCESSFULLY")
print("You can now ask questions based on the provided documents.")
while(True):
    print("quit for exit...")
    question=input("Enter Your Query:")
    if question.lower().strip()=="quit":
        break
    else:
        ask_llm(question)
        
    
   


     

     
#print("Total Docs:",len(docs))


    