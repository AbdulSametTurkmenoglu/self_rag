# Kendi Kendini Düzelten RAG (Self-Correcting RAG) Projesi

Bu proje, standart bir RAG (Retrieval-Augmented Generation) pipeline'ını, "kendi kendini düzeltme" veya "yansıtma" (reflection) adımlarıyla geliştiren bir mimari sunar.

Sistem, bir soruya sadece cevap vermekle kalmaz, aynı zamanda ürettiği ilk cevabı eleştirel bir gözle değerlendirir, eksiklerini ve hatalarını tespit eder (Reflection) ve bu eleştiriyi kullanarak daha doğru ve eksiksiz bir nihai cevap (Revision) üretir.

##  Mimari: Generate -> Reflect -> Revise

Bu proje, RAG sistemlerinin "halüsinasyon" görme veya eksik bilgi verme eğilimlerini azaltmak için 3 adımlı bir süreç kullanır:



1.  **Retrieve (Getir):** Soruya ilişkin belgeler LlamaIndex/FAISS kullanılarak bulunur.
2.  **Generate (Üret):** Bulunan belgeler (bağlam) kullanılarak bir "İlk Yanıt" üretilir.
3.  **Reflect (Değerlendir/Eleştir):** Ayrı bir LLM çağrısı, bu "İlk Yanıt"ı; eksik bilgi, tutarsızlık ve yanlış çıkarımlar açısından analiz eder.
4.  **Revise (Düzelt/Geliştir):** Son bir LLM çağrısı, hem orijinal bağlamı, hem "İlk Yanıt"ı hem de "Eleştiri" metnini alarak nihai, daha kaliteli bir cevap üretir.

##  Kullanılan Teknolojiler

* **LLM (Generation & Reflection):** `Anthropic Claude 3.5 Sonnet` (veya `src/config.py`'den değiştirilebilir)
* **Embedding Modeli:** `Ollama (nomic-embed-text)`
* **Vektör Veritabanı:** `FAISS`
* **Orkestrasyon:** `LlamaIndex`
* **Veri:** 42bin Haber (Türkçe haber metinleri)


##  Kurulum

### 1. Ön Gereksinimler
* **Ollama:** `nomic-embed-text` modelinin çalışması için gereklidir.
    ```bash
    ollama pull nomic-embed-text
    ```
* **Anthropic API Key:** Claude 3.5 Sonnet'i kullanmak için bir API anahtarı gereklidir.

### 2. Yerel Kurulum

1.  **Depoyu Klonlama:**
    ```bash
    git clone [https://github.com/AbdulSametTurkmenoglu/self_rag.git](https://github.com/AbdulSametTurkmenoglu/self_rag.git)
    cd kendi_kendini_duzelten_rag
    ```

2.  **Veri Ekleme:**
    `42bin_haber/news` klasöründeki tüm `.txt` dosyalarınızı `data/veri/42bin_haber/news/` klasörüne kopyalayın.

3.  **Sanal Ortam ve Kütüphaneler:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

4.  **.env Dosyası:**
    `.env.example` dosyasını `.env` olarak kopyalayın ve `ANTHROPIC_API_KEY`'inizi girin. `OLLAMA_BASE_URL`'in de doğru olduğundan emin olun.

##  Kullanım

Proje bir API sunucusu *değildir*. Çekirdek RAG mantığını test etmek için `run_test.py` script'ini çalıştırabilirsiniz.

```bash
python run_test.py
```

Script, `storage/` klasöründe bir index oluşturacak (veya varsa yükleyecek) ve ardından `test_queries` listesindeki soruları sırayla işleyecektir.

### Örnek Çıktı

Terminalde her soru için 3 aşamalı çıktıyı göreceksiniz:

```
================================================================================
 SORU: Türkiye ekonomisinde son gelişmeler neler?
================================================================================
[1/4] Belgeler getiriliyor...
[2/4] İlk yanıt oluşturuluyor...
[3/4] Yanıt eleştiriliyor (Reflection)...
[4/4] Nihai yanıt (Revision) oluşturuluyor...

--- İLK YANIT ---
Türkiye ekonomisinde... (Hızlı ama belki eksik bir cevap)

--- ELEŞTİRİ VE DEĞERLENDİRME ---
- Cevapta enflasyon oranından bahsedilmemiş.
- Faiz kararlarına değinilmemiş.
- Tarih bilgisi eksik.

--- NİHAİ DÜZELTME YANIT ---
(Eleştirileri dikkate alarak oluşturulmuş, daha detaylı ve doğru cevap)
================================================================================
```