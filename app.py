import streamlit as st
import sqlite3
import json
import math
from foundry_local_sdk import Configuration, FoundryLocalManager

st.set_page_config(page_title="Çevrimdışı Sanat RAG Asistanı", page_icon="🎨", layout="centered")

st.title("🎨 Çevrimdışı Sanat RAG Asistanı")
st.caption("Microsoft Foundry Local & SQLite Vektör Veritabanı ile %100 Yerel Sanat Rehberi")

# SDK İlklendirme (Güvenli Singleton Yapısı)
def get_manager():
    try:
        config = Configuration(app_name="art_rag_app")
        FoundryLocalManager.initialize(config)
    except Exception:
        # Zaten initialize edildiyse hatayı yok say
        pass
    return FoundryLocalManager.instance

def cosine_similarity(v1, v2):
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude_v1 = math.sqrt(sum(a * a for a in v1))
    magnitude_v2 = math.sqrt(sum(b * b for b in v2))
    if magnitude_v1 == 0 or magnitude_v2 == 0:
        return 0.0
    return dot_product / (magnitude_v1 * magnitude_v2)

def get_relevant_context(user_query, manager, top_k=2):
    emb_model = manager.catalog.get_model("qwen3-embedding-0.6b") or manager.catalog.get_model("text-embedding-gecko")
    if not emb_model.is_loaded:
        emb_model.load()
        
    emb_client = emb_model.get_embedding_client()
    query_vector = emb_client.generate_embeddings([user_query]).data[0].embedding
    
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

# Mesaj Geçmişi
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Sanat eseri veya ressam hakkında soru sorun..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Model yanıtı hazırlanıyor (Local LLM)..."):
            try:
                manager = get_manager()
                
                # 1. Alakalı içerik çekme
                relevant_docs = get_relevant_context(prompt, manager)
                context_text = "\n\n".join([f"--- Doküman ({doc['title']}) ---\n{doc['content']}" for doc in relevant_docs])
                
                # 2. Chat modeli yükleme ve tamamlama
                chat_model = manager.catalog.get_model("phi-3.5-mini")
                if not chat_model.is_loaded:
                    chat_model.load()
                
                chat_client = chat_model.get_chat_client()
                
                system_prompt = (
                    "Sen uzman bir sanat rehberisin. "
                    "Sana verilen BILGI BAGLAMI dışına çıkmadan, sadece bu bilgilere dayanarak yanıtla."
                )
                user_prompt = f"BILGI BAGLAMI:\n{context_text}\n\nKULLANICI SORUSU:\n{prompt}"
                
                response = chat_client.complete_chat([
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ])
                
                answer = response.choices[0].message.content
                st.markdown(answer)
                
                with st.expander("📚 Kullanılan Veritabanı Kaynakları"):
                    for doc in relevant_docs:
                        st.write(f"- **{doc['title']}** (Benzerlik Skoru: {doc['score']:.2f})")
                        
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.error(f"Hata oluştu: {e}")