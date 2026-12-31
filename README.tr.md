# riffgen

**Akor dizisi MIDI'sinden riff fikirleri üreten, yazma bloğu kırıcı bir araç.**

[English](README.md) · Türkçe

Bir akor dizisini MIDI olarak verirsin; riffgen o akorların üzerine oturan, rol etiketli **perde dizileri** (riff fikirleri)
üretir. Ritim üretmez: notalar her akorun süresine eşit aralıklı bir ızgaraya yerleşir (yer tutucu). Ritmi, vuruş
yerlerini ve son kararı sen verirsin. Amaç "doğru riff" yazmak değil, çeşitli ve beklenmedik hammadde sunmaktır.

## Özellikler

- Akor ve tonalite tespiti (arpej ve yoğun akor izleri için sabit pencere modu)
- **Manuel akor girişi**: MIDI dosyası yerine progresyonu elle yaz (`Am F C G`, `Cm9/G`, ...)
- 6 strateji: `ostinato`, `arpeggio`, `pedal`, `melodic`, `angular`, `crawl`
- **Outside** ayarı: akor ve gamın ne kadar dışına çıkılacağını 0-1 arasında kontrol eder
- **Sweep** modu: aynı iskeleti 5 farklı outside seviyesinde üretir, "dışarının" ne kattığını duyarsın
- Her nota rol etiketli (anchor / color / tension) ve sezgisel bir uyum skoru
- Birbirine çok benzeyen adaylar elenir
- Aynı seed aynı sonucu verir
- Tarayıcıda çalışan yerel arayüz: piano roll, ses önizleme, .mid indirme
- Komut satırı arayüzü
- Bağımlılıklar: [mido](https://github.com/mido/mido) ve [musiccore](https://github.com/latifyorum/musiccore)

## Dil

Arayüz, konsol çıktısı ve rapor İngilizce ve Türkçe destekler. Varsayılan İngilizcedir. Türkçe için `--lang tr` (örn. `python -m riffgen akorlar.mid --lang tr`, `python start_gui.py --lang tr`) ya da `RIFFGEN_LANG=tr` ortam değişkenini kullan. Web arayüzünde üst çubuktaki **TR/EN** düğmesi dili değiştirir ve tercihi tarayıcıda saklar.

## Hızlı başlangıç

Bu repoyu indir ya da klonla (GitHub'daki yeşil **Code** düğmesi), proje klasöründe bir terminal aç ve çalıştır:

```bash
pip install -r requirements.txt

python make_demo.py              # demo_chords.mid üretir (Am | F | Dm | E)
python -m riffgen.gui            # tarayıcıda arayüzü açar (veya start_gui.py'ye çift tıkla)
python -m riffgen demo_chords.mid   # veya komut satırından 16 aday üretir
python -m riffgen -c "Am F C G" --bpm 90   # veya MIDI yerine akorları elle yaz
```

Kurulum, belirli bir commit'e sabitlenmiş Musiccore paketini GitHub'dan alır. Kurulum sırasında Git erişilebilir olmalı.

Python 3.12'de test edildi; 3.9+ ile uyumlu olması hedeflenmiştir.

## Komut olarak kurulum (isteğe bağlı)

```bash
pip install .            # veya: pip install -e .   (geliştirme için, düzenlenebilir kurulum)
riffgen akorlar.mid      # python -m riffgen akorlar.mid ile aynı
riffgen-gui              # python -m riffgen.gui ile aynı
```

`pipx install .` da çalışır ve diğer Python paketlerinden ayrı tutar.

## Manuel akor girişi

MIDI dosyasına gerek yok: progresyonu yaz. Web arayüzünde **Manuel akor gir** sekmesini, komut satırında `-c` bayrağını kullan:

```bash
python -m riffgen -c "Am F C G" --bpm 90
python -m riffgen -c "Cm9 Fm7 | Bbmaj7 G7" --bars 2 --key Cm
```

Akorlar boşluk, virgül ya da `|` ile ayrılır. Her akor 4/4 ölçüde `--bars` ölçü sürer (varsayılan 1), tempo `--bpm` (varsayılan 120, izin verilen 20-300).
Bir akor kendi süresini `:N` ölçü olarak belirleyebilir: `Dm:2`, `G:0.5`, `C:1.5` (N pozitif ve 0.25'in katı olmalı; ondalık için virgül değil nokta kullan). `:N` o akor için `--bars` değerini ezer.

| Bölüm | Kabul edilenler |
|---|---|
| Kök | `A`-`G` (büyük/küçük harf), isteğe bağlı `#` veya `b` (`F#`, `Bb`; `♯`/`♭` de olur) |
| Tür | boş = majör, `m`, `dim`, `aug`, `sus2`, `sus4`, `5`, `6`, `m6`, `69`, `7`, `maj7`, `m7`, `m7b5`, `dim7`, `mmaj7`, `7sus4`, `7b5`, `7#5`, `9`, `m9`, `maj9`, `add9`, `madd9`, `7b9`, `7#9`, `maj7#11`, `11`, `m11`, `13` |
| Takma adlar | `maj`/`M` (majör), `min`/`-` (minör), `M7`/`Δ` (maj7), `M9` (maj9), `min9`/`-9` (m9), `min7b5`/`m7-5`/`ø` (m7b5), `mM7`/`mMaj7` (mmaj7), `+` (aug), `°` (dim), `sus` (sus4), `7sus` (7sus4), `aug7`/`+7` (7#5) |
| Yazım | parantezler yok sayılır (`C(add9)`, `Cm7(b5)`, `Cm(maj7)`); `♯`/`♭` her yerde olur; `6/9` = `69`; uzun adlarda büyük/küçük harf fark etmez (`Maj7`, `MIN9`, `Dim`, `SUS4`, `Add9`), ama tek harfli `M` (majör) ile `m` (minör) harf duyarlıdır |
| Slash bas | `C/G`, `Am7/E`: bas nota akordan ayrı saklanır (`C/E` ile `C` aynı değildir); akorda yoksa akor seslerine eklenir (kök akorun kökü olarak kalır) |

Bilinmeyen akor türü hata verir; asla sessizce majör üçlüye dönüşmez.

Tonalite akorlardan tahmin edilir (ilk akora ağırlık verilir). `Am7 F C G` gibi bazı progresyonlar A minor ile C major arasında gerçekten belirsizdir;
önemliyse `--key` (veya arayüzdeki **Tonalite** alanı) ile belirt.

## Arayüz

`python -m riffgen.gui` komutu `http://127.0.0.1:8766` adresinde yerel bir sayfa açar.

![RiffGen web arayüzü](docs/screenshots/riffgen.png)

1. **MIDI dosyası** sekmesinde bir akor MIDI'si seç ya da **Manuel akor gir** sekmesinde akorları yaz (BPM ve akor başına ölçü ile), ayarları yap, **Üret** (İngilizce arayüzde **Generate**) düğmesine bas.
2. Adayı listeden seç: piano roll'da rol renkleriyle görünür (yeşil anchor, sarı color, kırmızı tension) ve otomatik çalar.
3. **↑/↓** aday seçer. **Space** veya **Dinle** oynatmayı başlatır ya da durdurur. Ayar açıklaması için **ⓘ** simgesinin üzerine gel veya klavyeyle odaklan.
4. Tek bir adayı MIDI olarak veya tüm adayları tek MIDI dosyasında ayrı izler olarak indirebilirsin. **☆** ile işaretlediğin adayları **Yıldızlı MIDI’ler** düğmesiyle ayrı MIDI dosyaları içeren tek ZIP olarak indir.

Piano rolda düzenlemek istediğin riff adayını seç. Nota eklemek için boş bir hücreye tıkla veya dokun. Perdeyi veya zamanlamayı değiştirmek için notayı sürükle. Silmek için notaya sağ tıkla ya da notayı seçip **Delete** tuşuna bas. Dinleme ve MIDI indirme düzenlemelerini içerir.

`start_gui.py` dosyasına çift tıklayarak da başlatabilirsin (hangi klasörde olduğu fark etmez). Siyah pencere sunucudur: kapatırsan arayüz durur. Çift tıklayınca bir editör açılıyorsa dosyaya sağ tıkla, *Birlikte aç* ile Python'u seç. Port doluysa otomatik sonraki port denenir.

Sunucu yalnızca bu bilgisayardan erişilebilir (127.0.0.1). Önizlemede FreePats Clean #1 elektrogitar çalar. **Akorları da çal** piyano eşliği ekler. Başlatma seçenekleri arasında `--port` ve `--no-browser` bulunur. [Musiccore çalışma alanında](https://github.com/latifyorum/musiccore#musiccore-workspace) her modülde bir varyasyon seçip **Birlikte dinle** kutusunu işaretleyerek üç partiyi aynı anda başlatabilirsin.

## Komut satırı

```bash
python -m riffgen akorlarim.mid                  # 16 aday, outside 0'dan 0.9'a yayılır
python -m riffgen akorlarim.mid --sweep -n 4     # 4 iskelet x 5 outside seviyesi
python -m riffgen akorlarim.mid --key Em --grid 0.25 --seed 7
```

Çıktılar `riffgen_out/<dosya adı>/` içine yazılır:

| Dosya | İçerik |
|---|---|
| `01_ostinato_o000_s339564.mid` ... | Her aday ayrı MIDI. Ad: sıra, strateji, outside seviyesi, seed |
| `all_candidates.mid` | Hepsi tek dosyada, her aday ayrı track |
| `report.txt` | Akor akor nota isimleri, rol işaretleri ve skorlar |
| `candidates.json` | Aynı bilgi makine okunur biçimde |

| Bayrak | Anlamı |
|---|---|
| `-n 16` | Aday sayısı (sweep'te iskelet sayısı) |
| `--grid 0.5` | Nota başına vuruş. 1 = dörtlük, 0.5 = sekizlik, 0.25 = onaltılık |
| `--outside 0.4` | Tüm adaylar için sabit outside seviyesi (0-1) |
| `--outside-range 0 0.9` | Adaylar bu aralıkta güvenliden riskliye yayılır (varsayılan) |
| `--sweep` | Her iskelet için 5 outside seviyesi (0, .25, .5, .75, 1) |
| `--strategies crawl pedal` | Yalnızca bu stratejiler |
| `--key Am` | Tonaliteyi elle belirle (`F#m`, `Bb`, `"C minor"`) |
| `--window 4` | Akorları sabit pencerelerle (vuruş) çöz; arpej veya yoğun akor izleri için |
| `--low 40 --high 72` | Perde aralığı (MIDI numarası; 40 = E2, 72 = C5) |
| `--seed 7` | Aynı seed aynı sonucu verir |
| `--no-loop` | Son akordan ilkine geçişi hesaba katma |
| `--flat-velocity` | Velocity'yi role göre kodlama |
| `-c "Am F C G"`, `--chords` | MIDI dosyası yerine akorları yaz (ikisi de verilirse akor metni kullanılır) |
| `--bpm 120` | Manuel akorlar için tempo (20-300) |
| `--bars 1` | Manuel akorlar için akor başına ölçü (1-16) |
| `--lang tr` | Arayüz dili: `en` (varsayılan) veya `tr`; `RIFFGEN_LANG` ile de ayarlanır |

## Rol etiketleri

Her nota, üretildiği anki niyete değil, sonuçta ortaya çıkan perdeye göre etiketlenir:

- **anchor**: akorun içinde bir ses. Uzun ve güçlü vuruşa uygun. Velocity 100.
- **color**: tonalitenin gamından ama akor dışı. Velocity 84.
- **tension**: gam dışı. Kısa ve zayıf vuruşta renk gibi, uzun ve güçlü vuruşta hata gibi duyulur. Velocity 66.

`report.txt` içinde işaretler: düz = anchor, `~` = color, `!` = tension.

Tension notaları üç türden gelir: **approach** (sonraki akor sesine yarım ton yaklaşan, her zaman çözülür),
**modal** (b2, b5, minörde doğal 7 gibi karakteristik "dışarı" sesler) ve **chromatic** (önceki notanın yarım ton
komşusu, yalnızca yüksek outside'da). Tension yalnızca ızgaranın zayıf (tek numaralı) konumlarına konur.

## Uyum skoru

0-100 arasıdır; 100 = tüm notalar akor sesi. Her notanın akordaki seslerle yarım ton, tritone ve ikili sürtünmesine
bakar. Gam içindeki notalar ve akor sesine adımla çözülen tension notaları daha hafif cezalanır.
**Bu sezgisel bir göstergedir, hüküm değil.** Adayları sıralamak için kullan; "kulağa uyumlu geliyor mu" sorusunun
cevabı parçanın içinde, kulağında.

## Nasıl çalışır

```
akor MIDI → akor/tonalite analizi → strateji + outside → perde dizisi → rol etiketi + skor → MIDI / arayüz
```

Her rastgele karar tek bir seed'den önceden çekilen tablodan gelir; bu yüzden aynı seed aynı riff'i verir ve outside
yükseldikçe aynı iskelete tension notaları eklenir. Bir akor, stratejiye göre ilk akorun şeklini kendi seslerine
uyarlayarak tekrar edebilir (motif tekrarı).

## Sınırlar

- Ritim yok; ızgara yer tutucu.
- Tonalite tahmin edilir (ilk akor ağırlıklı). Yanlışsa `--key` ile düzelt.
- Gitar katmanı (perde/tel haritası, oynanabilirlik) yok; yalnızca perde aralığı sınırı var.
- Uyum skoru sezgiseldir.
- Manuel akorlar 4/4 varsayar. Bir akor en az çeyrek ölçü (`:0.25`) sürer ve süresi bunun katıdır.
- Slash akorun bas notası akor seslerine eklenir ama akor etiketinde görünmez.

## Proje yapısı

```
riffgen/
├── io_midi.py     MIDI okuma/yazma
├── analysis.py    akor segmentasyonu, akor ve tonalite tespiti
├── generator.py   stratejiler, outside kontrolü, çeşitlilik filtresi
├── scoring.py     rol etiketleri ve uyum skoru
├── report.py      report.txt / candidates.json
├── gui.py         yerel web sunucusu
├── index.html     arayüz (piano roll + ses önizleme)
├── i18n.py        İngilizce/Türkçe metinler
└── cli.py         komut satırı
tests/             python -m pytest
```

Akor yazımı kuralları (türler, takma adlar, slash bas, `:N` süreleri) ile `Key`, `pc_name` ve gamlar ortak `musiccore` paketinde durur.

## Test

```bash
pip install pytest
python -m pytest
```

## Lisans

[MIT](LICENSE)
