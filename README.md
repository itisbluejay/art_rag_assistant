# 🎨 Offline Art RAG Assistant (Çevrimdışı Sanat Rehberi)

Microsoft Foundry Local ve SQLite Vektör Veritabanı mimarisi kullanılarak geliştirilmiş, **%100 yerel ve internet bağlantısı gerektirmeyen** yapay zeka tabanlı bir sanat rehberi uygulaması.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Microsoft Foundry Local](https://img.shields.io/badge/AI-Microsoft%20Foundry%20Local-0078D4)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)

## 📌 Özellikler
- **Tamamen Çevrimdışı (Offline) Çalışma:** Bulut servislerine veya dış API anahtarlarına ihtiyaç duymaz.
- **Vektör Arama (Vector Search):** Sanat eserleri ve ressam biyografileri SQLite üzerinde Kosinüs Benzerliği (Cosine Similarity) ile anlamsal olarak aranır.
- **RAG Mimarisi:** Model, uydurma (hallucination) bilgi üretmek yerine doğrudan veritabanındaki kaynak bağlamdan (context) beslenir.
- **İnteraktif Web Arayüzü:** Streamlit tabanlı şık ve kullanımı kolay sohbet paneli.

## 🏗️ Sistem Mimarisi
1. **Veri Depolama & Embedding:** Metin verileri `qwen3-embedding-0.6b` modeli ile vektörleştirilerek SQLite veritabanına kaydedilir.
2. **Retrieval (Bilgi Getirme):** Kullanıcı sorusu vektöre dönüştürülüp veritabanında en alakalı dokümanlar taranır.
3. **Generation (Yanıt Üretimi):** Elde edilen bağlam, `phi-3.5-mini` modeline iletilerek doğru yanıt oluşturulur.

## 🚀 Kurulum ve Çalıştırma

1. Repoyu klonlayın:
   git clone https://github.com/kullanici_adi/art_rag_assistant.git
   cd art_rag_assistant

2. Sanal ortamı oluşturun ve aktif edin:
   python -m venv venv
   .\venv\Scripts\activate

3. Gerekli paketleri yükleyin:
   pip install foundry-local-sdk streamlit

4. Veritabanını ilklendirin ve vektörleri oluşturun:
   python init_db.py
   python generate_embeddings.py

5. Uygulamayı başlatın:
   streamlit run app.py