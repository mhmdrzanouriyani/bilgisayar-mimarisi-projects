# BLM230 — Hamming Hata Düzeltme Kodu Simülatörü

Proje, **8, 16 ve 32 bit** veri için klasik Hamming (tek bit hata düzeltme) kodunu gösterir: parite üretimi, bellekte saklama, isteğe bağlı tek bit hata enjeksiyonu, **sendrom** hesabı ve hatalı bitin tespiti / düzeltilmesi.

## Çalıştırma

```bash
python app.py
```

Python 3.10+ önerilir. Arayüz **tkinter** kullanır (ekstra paket yok).

## Dosyalar

| Dosya | Açıklama |
|--------|-----------|
| `hamming_core.py` | Kodlama, sendrom, tek bit düzeltme |
| `app.py` | Grafik arayüz |

## Kullanım özeti

1. Veri uzunluğunu (8 / 16 / 32) seçin.
2. İkili veriyi girin (MSB solda, boşluksuz).
3. **Hamming kodunu hesapla ve belleğe yaz** — kod kelimesi ve parite/veri ayrımı gösterilir.
4. İsterseniz **tek bit çevir** ile belirtilen pozisyonda hatayı simüle edin.
5. **Sendromu hesapla** — sendrom 0 değilse, hatalı pozisyon (tek hata modelinde) gösterilir.
6. **Düzelt** — sendroma göre ilgili bit çevrilir; çıkan veri gösterilir.

Kod kelimesinde **pozisyon 1**, ekranda gösterilen dizinin **en sağı** (LSB tarafı) olarak alınır; pozisyonlar 1…n soldan n’ye doğru artar (standart Hamming indekslemesi).

## Teslim

https://drive.google.com/file/d/17e2xVKYGFclV834gemh2um37H5u9T4zb/view?usp=sharing