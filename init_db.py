import sqlite3

def init_db():
    conn = sqlite3.connect("art_knowledge_base.db")
    cursor = conn.cursor()
    
    # Tabloyu oluştur
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS art_docs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            type TEXT NOT NULL,
            content TEXT NOT NULL,
            embedding TEXT
        )
    """)
    
    # Mevcut verileri temizle (Üst üste binmemesi için)
    cursor.execute("DELETE FROM art_docs")
    
    # Genişletilmiş Sanat Veri Seti
    docs = [
        # --- TABLOLAR VE ESERLER ---
        ("Mona Lisa", "Artwork", "Mona Lisa, Leonardo da Vinci tarafindan 16. yuzyilda yapilmis dunyanin en unlu portresidir. Tablodaki kadinin gizemli gulumsemesi ve sfumato teknigiyle yapilmis yumusak gecisler eserin en belirgin ozelliklerindendir. Paris'teki Louvre Müzesi'nde sergilenmektedir."),
        ("Starry Night (Yildizli Gece)", "Artwork", "Vincent van Gogh tarafindan 1889'da Saint-Rémy-de-Provence'taki akil hastanesindeki odasindan gorunen gece manzarasini resmeder. Mavi ve sari tonlarin hakim oldugu eser, Van Gogh'un duygusal calkantilarini ve gokyuzunun dinamizmini yansitir."),
        ("Guernica", "Artwork", "Pablo Picasso tarafindan 1937 yilinda yapilan Guernica, İspanya İc Savasi sirasinda Nazi Almanya'sinin Guernica kasabasini bombalamasini konu alir. Kubizm akiminin en buyuk yapitlarindan biri olan bu devasa siyah-beyaz tablo, savasin vahsetini ve acisini simgeler."),
        ("Son Aksam Yemegi (The Last Supper)", "Artwork", "Leonardo da Vinci'nin Milano'daki Santa Maria delle Grazie manastirinin duvarina yaptigi fresktir. Hz. İsa'nin havarileriyle yedigi son yemegi ve havarilerden birinin kendisine ihanet edecegini acikladigi ani dramatik bir sekilde tasvir eder."),
        ("Inci Kupeli Kiz (Girl with a Pearl Earring)", "Artwork", "Johannes Vermeer tarafindan 1665 civarinda yapilan bu tablo, 'Kuzeyin Mona Lisa'si' olarak anilir. Odaktaki kiz figuru, egzotik turkani ve kulagindaki buyuk inci kupeyle izleyiciye dogru bakar. Eser Lahey'deki Mauritshuis Muzesi'ndedir."),
        ("Bellegin Azmi (The Persistence of Memory)", "Artwork", "Salvador Dali tarafindan 1931'de tamamlanan bu gercekustu (surrealist) tablo, eriyen saatler olarak da bilinir. Zamanin esnekligini ve goreceliligini simgeleyen eser, New York Modern Sanat Muzesi'nde (MoMA) sergilenmektedir."),
        ("Scream (Ciglik)", "Artwork", "Edvard Munch tarafindan 1893'te yapilan Ciglik tablosu, dışavurumculuk (ekspresyonizm) akiminin sembolüdür. İnsanin modern dunyadaki varolussal kaygisini ve bunalimini kan kirmizisi bir gokyuzu altinda bagiran bir figurle anlatir."),
        
        # --- RESSAMLAR VE BİYOGRAFİLER ---
        ("Vincent van Gogh", "Artist", "1853-1890 yillari arasinda yasamis Hollandali Post-Empresyonist ressamdir. Yasami boyunca derin psikolojik sorunlar ve yalnizlik cekmisti. Hayatindayken sadece birkac tablo satabilmis olsa da, olumunden sonra bati sanat tarihinin en etkili figurlerinden biri olmustur."),
        ("Leonardo da Vinci", "Artist", "Ronesans doneminin en buyuk dehalarindan biri olan İtalyan ressam, heykeltiras, mimar ve mucittir. Anatomi, optik ve muhendislik alanlarinda calismalar yapmis, sanat eserlerinde kusursuz perspektif ve sfumato teknigini kullanmistir."),
        ("Pablo Picasso", "Artist", "1881-1973 yillari arasinda yasamis İspanyol ressam ve heykeltirastir. Georges Braque ile birlikte Kubizm akiminin kurucusudur. 20. yuzyil sanatini derinden etkilemis, Mavi Donem, Pembe Donem ve Kubizm gibi farkli evrelerde binlerce eser uretmistir."),
        ("Frida Kahlo", "Artist", "1907-1954 yillari arasinda yasamis Meksikali ressamdir. Gecirdigi agir trafik kazasi ve yasadigi fiziksel acilar eserlerinin ana temasini olusturur. Otoportreleriyle taninir; Meksika halk kulturu, aci, kimlik ve feminizm temalarini islemiştir."),
        ("Claude Monet", "Artist", "1840-1926 yillari arasinda yasamis Fransiz ressam ve İzlenimcilik (Empresyonizm) akiminin kurucusudur. Isigin ve renklerin anlik degisimlerini tuvale aktarmaya odaklanmistir. Niluferler (Water Lilies) serisi en unlu yapitlarindandir."),

        # --- SANAT AKIMLARI VE OLAYLAR ---
        ("Empresyonizm (Izlenimcilik)", "Movement", "19. yuzyilin ikinci yarisinda Fransa'da ortaya cikan sanat akimidir. Sanatcilar atolye disina cikarak dogadaki anlik isik, renk ve atmosfer degisimlerini hizli firca darbeleriyle tuvale aktarmislardir. Claude Monet akimin öncüsüdür."),
        ("Kubizm", "Movement", "20. yuzyil baslarinda Picasso ve Braque tarafindan gelistirilen akimdir. Nesneleri ve insan figurlerini geleneksel perspektif yerine geometrik sekillere bolerek ayni anda birden fazla acidan gostermeyi hedefler."),
        ("Surrealizm (Gercekustuculuk)", "Movement", "1920'lerde ortaya cikan, bilincalti, ruyalar ve mantik disi imgeleri sanatin merkezine koyan akimdir. Salvador Dali ve René Magritte akimin en onemli temsilcilerindendir.")
    ]
    
    cursor.executemany("INSERT INTO art_docs (title, type, content) VALUES (?, ?, ?)", docs)
    conn.commit()
    conn.close()
    print(f"Başarılı! Toplam {len(docs)} adet doküman veritabanına eklendi.")

if __name__ == "__main__":
    init_db()