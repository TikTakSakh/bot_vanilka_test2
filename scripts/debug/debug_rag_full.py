
import asyncio
import os
import shutil
from services.rag_service import rag_service
from services.drive_service import drive_service # To ensure it's loaded

async def test_rag():
    print("Testing RAG Service...")
    
    # 1. Force refresh to ensure index exists with CURRENT embeddings
    print("Refreshing knowledge base...")
    try:
        success = await rag_service.refresh_knowledge_base()
        print(f"Refresh success: {success}")
    except Exception as e:
        print(f"Refresh failed: {e}")
        import traceback
        traceback.print_exc()

    # Let's try to query first.
    print("Querying 'hello'...")
    res = await rag_service.query("hello")
    print(f"Result: {res}")
    
    print("Querying empty string...")
    res = await rag_service.query("")
    print(f"Result empty: {res}")

    
    if "ошибка" in res or "не загружена" in res:
        print("Index likely empty. Attempting simple ingestion manually for test.")
        
        # Manually ingest
        from langchain.schema import Document
        docs = [Document(page_content="Vanilka is a great cake shop. We sell bento cakes.")]
        
        rag_service.vector_store = rag_service.vector_store or "dummy" # just to pass check if needed? no, we need real FAISS
        
        from langchain_community.vectorstores import FAISS
        rag_service.vector_store = FAISS.from_documents(docs, rag_service.embeddings)
        rag_service.retriever = rag_service.vector_store.as_retriever()
        
        # Re-init chain mechanism manually essentially (copying logic from rag_service)
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.runnables import RunnablePassthrough
        from langchain_core.output_parsers import StrOutputParser
        
        template = "Context: {context} Question: {question} Answer:"
        prompt = ChatPromptTemplate.from_template(template)
        
        rag_service.chain = (
            {"context": rag_service.retriever, "question": RunnablePassthrough()}
            | prompt
            | rag_service.llm
            | StrOutputParser()
        )
        
        print("Retrying query after manual ingestion...")
        res = await rag_service.query("What does Vanilka sell?")
        print(f"Result: {res}")

if __name__ == "__main__":
    asyncio.run(test_rag())
