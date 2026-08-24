import sqlite3
import json
import math
from foundry_local_sdk import Configuration, FoundryLocalManager

def cosine_similarity(v1, v2):
    """İki vektör arasındaki Kosinüs Benzerliğini hesaplar."""
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude_v1 = math.sqrt(sum(a * a for a in v1))
    magnitude_v2 = math.sqrt(sum(b * b for b in v2))
    if magnitude_v1 == 0 or magnitude_v2 == 0:
        return 0.0
    return dot_product / (magnitude_v1 * magnitude_v2)

def search_similar_docs(user_query, top_k=2):
    print(f"\n--- Soru için arama yapılıyor: '{user_query}' ---")
    
    # 1. Embedding Modelini Başlat
    config = Configuration(app_name="art_rag_app")
    FoundryLocalManager.initialize(config)
    manager = FoundryLocalManager.instance
    
    model = manager.catalog.get_model("qwen3-embedding-0.6b") or manager.catalog.get_model("text-embedding-gecko")
    if not model.is_loaded:
        model.load()
        
    embedding_client = model.get_embedding_client()
    
    # 2. Kullanıcının sorusunu vektöre dönüştür
    query_response = embedding_client.generate_embeddings([user_query])
    query_vector = query_response.data[0].embedding
    
    # 3. Veritabanındaki tüm kayıtları çekip karşılaştır
    conn = sqlite3.connect("art_knowledge_base.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, type, artist, content, embedding FROM art_docs")
    rows = cursor.fetchall()
    
    results = []
    for row in rows:
        doc_id, title, doc_type, artist, content, embedding_json = row
        if embedding_json:
            doc_vector = json.loads(embedding_json)
            score = cosine_similarity(query_vector, doc_vector)
            results.append({
                "title": title,
                "type": doc_type,
                "artist": artist,
                "content": content,
                "score": score
            })
            
    conn.close()
    
    # Skoruna göre yüksekten düşüğe sırala ve top_k kadar getir
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

if __name__ == "__main__":
    # Test Arama
    top_matches = search_similar_docs("Mona Lisa tablosunun hikayesi nedir?")
    print("\nEn Alakalı Bulunan İçerikler:")
    for match in top_matches:
        print(f"-> [Skor: {match['score']:.4f}] {match['title']} ({match['type']}): {match['content'][:80]}...")