import sqlite3
import json
from foundry_local_sdk import Configuration, FoundryLocalManager

def generate_embeddings():
    print("--- Metinler Vektörleştiriliyor (Embedding) ---")
    
    # 1. Foundry Local Modelini Başlat (Embedding modeli için)
    config = Configuration(app_name="art_rag_app")
    FoundryLocalManager.initialize(config)
    manager = FoundryLocalManager.instance
    
    # Embedding modeli olarak varsayılan küçük modeli yüklüyoruz
    embedding_model_alias = "qwen3-embedding-0.6b"
    model = manager.catalog.get_model(embedding_model_alias)
    
    if not model:
        # Alternatif embedding modeli
        embedding_model_alias = "text-embedding-gecko"
        model = manager.catalog.get_model(embedding_model_alias)
        
    if not model:
        print("Embedding modeli katalogda bulunamadı.")
        return

    print(f"Embedding modeli hazırlanıyor: {model.alias}")
    if not model.is_cached:
        print("Embedding modeli indiriliyor...")
        model.download()
    if not model.is_loaded:
        model.load()
        
    embedding_client = model.get_embedding_client()

    # 2. SQLite Veritabanına Bağlan
    conn = sqlite3.connect("art_knowledge_base.db")
    cursor = conn.cursor()
    
    # Veritabanındaki tüm sanat dokümanlarını çek
    cursor.execute("SELECT id, title, content FROM art_docs")
    rows = cursor.fetchall()
    
    for row in rows:
        doc_id, title, content = row
        print(f"Vektör üretiliyor: {title}...")
        
        # Metni vektöre dönüştür
        response = embedding_client.generate_embeddings([content])
        vector = response.data[0].embedding
        
        # Vektörü JSON string olarak veritabanına kaydet
        vector_json = json.dumps(vector)
        cursor.execute("UPDATE art_docs SET embedding = ? WHERE id = ?", (vector_json, doc_id))
        
    conn.commit()
    conn.close()
    print("\nTüm metinler başarıyla vektörleştirildi ve SQLite'a kaydedildi!")

if __name__ == "__main__":
    generate_embeddings()