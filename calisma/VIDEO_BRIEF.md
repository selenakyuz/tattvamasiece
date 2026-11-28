# VIDEO BRIEF — Cüneyt Asan ("Usta") Instagram hikayesi, tek örnek video

Usta bu videoyu KENDİ hesabında paylaşacak. Haber/röportaj dili yok, "— Cüneyt Asan" imzası yok. Usta takipçisine birinci ağızdan konuşur ya da hiç konuşmaz.
Kullanıcı onayladığı örnek: onizleme/video/01_aklim_yeni_islerde_v2.mp4 (Gemini videosu + klon ses + kelime kelime altyazı). Bu formatı KOPYALAMA; kendi stilini üret.

## Çıktı
- Tek dosya: onizleme/video/<NO>_<kisa_ad>.mp4 — 1080x1920, 30 fps, H.264 (yuv420p, +faststart), AAC ses, en fazla 15.0 sn, dosya boyutu 14 MB altı (gerekirse crf ile ayarla).
- Kurgu betiği: calisma/<NO>_<kisa_ad>.py (Python + Pillow + numpy + ffmpeg; hepsi kurulu).
- Bitince 3-4 kareyi ffmpeg ile çıkarıp Read ile KENDİN bak; şapka, yazı, kırpma, filigran kontrolü yap. Hatalıysa düzelt.

## Materyal (proje kökü /home/user/tattvamasiece)
Videolar (materyal/eski_videolar/):
- gemini_A_15sn.mp4 (720x1280, 24fps): 0-~2.5 sn siyah-beyaz kepenk açılışı, ~2.5-5 sn şapkasını düzeltiyor, ~5-15 sn kasap tezgahında bıçak biliyor. DİKKAT: ~5. saniyeden sonra görüntüye GÖMÜLÜ "Tezgahın başındayım. Hala kuruyorum." yazısı var (alt-orta, yükseklik ~%70-80). Ses kanalında Gemini'nin konuştuğu YABANCI bir ses var ("Benim işim bitmedi..."), bu Usta değil: o sesi KULLANMA (sessize al).
- gemini_B_15sn.mp4: 01 numaralı videoda kullanıldı; sen kullanma.
- mevsimin_isi_cinar_45sn.mp4: çınar gövdesinde sürgün, ŞAPKA YOK. gunaydin_etiket_10sn.mp4: eldivenli el, et, Günaydın etiketi, ŞAPKA YOK. Bunlar ancak aynı videoda başka karelerde şapka varsa ara çekim olarak (kısa) kullanılabilir.
Fotoğraflar 4x netleştirilmiş (materyal/fotograflar_4x/, PNG): F01 (siyah fötr, çay, kırmızı atkı), F02 (AI, arkadan, Erzincan manzarası; ALTTA BASTON VAR, kırpılmalı: y<%75), F03 (kahve geniş kenarlı şapka; sol üstte TV logosu ve göğüste isim yazısı var, kırpılmalı), F04 (işaret parmağı; sağda dikey filigran, altta başlık bandı var, kırpılmalı), F05 (siyah şapka, çelik eldiven, et — en güçlü kare), F06 (Solotürk ceketi; altyazı ve filigran var, dikkat). F07 KULLANILMAZ (şapka yok).
Usta'nın klon sesi, hazır kayıtlar (materyal/ses/), yazıya dökümü kelime zamanlarıyla: calisma/transkript.json
- klon_17: gece tuz odası, çırak Emek çay getiriyor; "Çelik yalan söylemez. Acele edeni de üşengeci de sesinden tanır." (~37.4-41.3 sn); "Böyle devredilir dünya..." gibi devir/veda tonlu kısımları KULLANMA.
- klon_27: "Kaldırımdaki Çocuğa" şiiri. "Dünyada yoksa ilki sen ol" (27.2-29.7) ve "Ağladın mı" kısımlarını KULLANMA.
- klon_44: "Hala erken kalkıyorum" vb. "10 yaşında", "2000 kişilik" geçen cümleleri KULLANMA (doğrulanmamış rakam).
- klon_47: "Kimse sana sandalyeni getirmez... Masaya oturacaksan sandalyeni kendin çekeceksin." "Yedi kişi başladık üç kişi yürüdük" KULLANMA.
- klon_48: "Kaybetmekten mi korkuyorsun? ... Cesaret yanlış yapmayacağına inanmak değildir. Yanlıştan sonra da karar verebilmektir."
- klon_49/50: "Çocuklara bir meslekten fazlasını verin ... öğrenmeyi de öğretirsen henüz var olmayan meslekleri bile kurabilir."
- klon_51: 01'de kullanıldı; kullanma.
Transkriptteki yazım hataları var (ör. "Nergan" = "Nereden"); ekrana yazarken düzelt. Ekranda şapkalı harf kullanma ("Hala", "dükkan").

## Kırmızı çizgiler
- Her karede Usta'nın başında fötr ya da kadrajda bir fötr. Şapkasız kare uzun süre kalmaz (en fazla 1 sn ara çekim).
- Yaş, veda, nostalji hüznü, baston yok. Ana duygu: "Bu adam hala kuruyor."
- Ekrandaki yeni cümleler imzasız, Usta'nın kendi sesi gibi; uydurma cümleyi "Usta dedi ki" diye sunma. Rakam/tarih/şube sayısı yazma. Nusret adı yok. Şarkı sözü yok, telifli müzik yok (müzik dosyası yok; ses = klon kaydı ve/veya videoların kendi ortam sesi; Gemini A'daki yabancı konuşma sesi hariç).
- Üçüncü taraf logo/filigran/altyazı görünmez (kırp).
- Tasarım: modern, temiz; aksan rengi koyu kırmızı #B3001B; yazı fontu /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf ya da liberation serif. "Yaşlı" duran efekt (sepya, eskitme) yok.
- Hiçbir ücretli üretim API'si (ElevenLabs vb.) çağırma, hiçbir şey paylaşma/yükleme. git commit/push YAPMA (ana oturum yapacak).

## Son mesajında döndür
1. Dosya yolu, süre, boyut.
2. Stilin 2 cümlelik tarifi; ekranda yazı var mı, ses ne.
3. Ekrandaki yazının tam metni (varsa) ve kullanılan ses aralığı.
4. Hangi kırmızı çizgiyi nasıl kontrol ettin (kısa liste).
