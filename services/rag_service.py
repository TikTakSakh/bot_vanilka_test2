
import logging
import os
import shutil
from typing import List

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from config import config
from services.drive_service import drive_service

class RagService:
    def __init__(self):
        self.vector_store = None
        self.retriever = None
        self.chain = None
        self._initialize_components()

    def _initialize_components(self):
        if not config.OPENAI_API_KEY:
            logging.warning("OpenAI API Key is missing. RAG service disabled.")
            return


        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Load Vector Store (if exists)
        if os.path.exists(config.FAISS_INDEX_PATH):
            try:
                self.vector_store = FAISS.load_local(
                    config.FAISS_INDEX_PATH, 
                    self.embeddings,
                    allow_dangerous_deserialization=True # Trusted local source
                )
                self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 4})
            except Exception as e:
                logging.error(f"Failed to load FAISS index: {e}")
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model="gpt-4o-mini", 
            api_key=config.OPENAI_API_KEY, 
            base_url=config.OPENAI_BASE_URL
        )
        
        # Create Chain
        template = """You are a helpful assistant for the 'Vanilka' bento-cake shop.
        Use the following pieces of context to answer the question at the end.
        If you don't know the answer, just say that you don't know, don't try to make up an answer.
        Keep the answer concise and friendly.
        
        Context:
        {context}
        
        Question: {question}
        
        Answer:"""
        prompt = ChatPromptTemplate.from_template(template)
        
        if self.retriever:
            self.chain = (
                {"context": self.retriever, "question": RunnablePassthrough()}
                | prompt
                | self.llm
                | StrOutputParser()
            )

    async def refresh_knowledge_base(self):
        """Downloads file from Drive, chunks it, and updates the vector store."""
        if not config.GOOGLE_DRIVE_FILE_ID:
            logging.error("No Google Drive File ID configured.")
            return False

        content = drive_service.download_file(config.GOOGLE_DRIVE_FILE_ID)
        if not content:
            logging.error("Failed to retrieve content from Drive.")
            return False
        
        # Text Splitting
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        docs = splitter.create_documents([content])
        
        logging.info(f"Ingesting {len(docs)} chunks into FAISS...")
        
        # Create new index from documents
        self.vector_store = FAISS.from_documents(docs, self.embeddings)
        self.vector_store.save_local(config.FAISS_INDEX_PATH)
        
        # Update retriever and chain
        self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 4})
        
        # Re-create chain in case it wasn't initialized
        template = """You are a helpful assistant for the 'Vanilka' bento-cake shop.
        Use the following pieces of context to answer the question at the end.
        If you don't know the answer, just say that you don't know, don't try to make up an answer.
        Keep the answer concise and friendly.
        
        Context:
        {context}
        
        Question: {question}
        
        Answer:"""
        prompt = ChatPromptTemplate.from_template(template)
        
        self.chain = (
            {"context": self.retriever, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        logging.info("Knowledge base updated successfully.")
        return True

    async def query(self, question: str) -> str:
        if not question or not question.strip():
             logging.warning("Empty question received.")
             return "Пожалуйста, задайте текстовый вопрос."

        if not self.chain:
            # Try to refresh if no chain (maybe first run)
            if not self.vector_store:
                 return "База знаний не загружена. Пожалуйста, подождите или перезапустите бота."
            return "Извините, я сейчас не могу отвечать на вопросы (ошибка инициализации)."
        
        try:
            return await self.chain.ainvoke(question)
        except Exception as e:
            logging.error(f"Error querying RAG: {e}")
            return "Произошла ошибка при поиске информации."

rag_service = RagService()
