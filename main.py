import sys
import sqlite3
import json
import math
from foundry_local_sdk import Configuration, FoundryLocalManager

def cosine_similarity(v1, v2):
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude_v1 = math.sqrt(sum(a * a for a in v1))
    magnitude_v2 = math.sqrt(sum(b * b for b in v2))
    if magnitude_v1 == 0 or magnitude_v2 == 0:
        return 0.0
    return dot_product / (magnitude_v1 * magnitude_v2)

def get_relevant_context(user_query, top_k=2):
    """Veritabanından soruyla en alakalı dokümanları bulur."""
    config = Configuration(app_name="art_rag_app")
    FoundryLocalManager.initialize(config)
    manager = FoundryLocalManager.instance
    
    # Embedding Modeli
    emb_model = manager.catalog.get_model("qwen3-embedding-0.6b") or manager.catalog.get_model("text-embedding-gecko")
    if not emb_model.is_loaded:
        emb_model.load()
        
    emb_client = emb_model.get_embedding_client()
    query_vector = emb_client.generate_embeddings([user_query]).data[0].embedding
    
    # SQLite Taraması
    conn = sqlite3.connect("art_knowledge_base.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, type, content, embedding FROM art_docs")
    rows = cursor.fetchall()
    
    results = []
    for row in rows:
        title, doc_type, content, embedding_json = row
        if embedding_json:
            doc_vector = json.loads(embedding_json)
            score = cosine_similarity(query_vector, doc_vector)
            results.append({"title": title, "type": doc_type, "content": content, "score": score})
            
    conn.close()
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

def run_rag_pipeline(user_query):
    print(f"\n==================================================")
    print(f"Soru: {user_query}")
    print(f"==================================================")
    
    # 1. RETRIEVAL: Alakalı bilgileri çek
    print("\n1. Veritabanında vektör araması yapılıyor...")
    relevant_docs = get_relevant_context(user_query)
    
    context_text = "\n\n".join([f"--- Doküman ({doc['title']}) ---\n{doc['content']}" for doc in relevant_docs])
    
    print("\nBulunan Alakalı Bağlam (Context):")
    for doc in relevant_docs:
        print(f" - [{doc['score']:.2f}] {doc['title']}")
        
    # 2. PROMPT AUGMENTATION: Bağlamı komuta ekle
    system_prompt = (
        "Sen uzman bir sanat rehberisin. "
        "Sana verilen BILGI BAGLAMI dışına çıkmadan, sadece bu bilgilere dayanarak kullanıcının sorusunu yanıtla. "
        "Eğer bilgi bağlamında cevap yoksa 'Bu konuda veritabanımda bilgi bulunmuyor' de."
    )
    
    user_prompt = f"BILGI BAGLAMI:\n{context_text}\n\nKULLANICI SORUSU:\n{user_query}"
    
    # 3. GENERATION: LLM Yanıtı Üret
    print("\n2. LLM yanıtı oluşturuluyor...")
    manager = FoundryLocalManager.instance
    chat_model = manager.catalog.get_model("phi-3.5-mini")
    if not chat_model.is_loaded:
        chat_model.load()
        
    chat_client = chat_model.get_chat_client()
    
    response = chat_client.complete_chat([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ])
    
    print("\n==================================================")
    print("SANAT ASİSTANI YANITI:")
    print("==================================================")
    print(response.choices[0].message.content)

if __name__ == "__main__":
    print("\n==================================================")
    print("   Çevrimdışı Sanat RAG Asistanı Hazır! (Çıkış: 'q')   ")
    print("==================================================")
    
    while True:
        user_input = input("\nSanat veya Sanatçı Sorusunu Sorun: ")
        if user_input.lower().strip() in ['q', 'cikis', 'exit']:
            print("Sistemden çıkılıyor. İyi günler!")
            break
        if not user_input.strip():
            continue
            
        run_rag_pipeline(user_input)