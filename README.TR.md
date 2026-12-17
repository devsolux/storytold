<img src="assets/icon.png" alt="Storytold simgesi: yer imli açık bir kitap" width="96" height="96">

# Storytold

**Yerel yaratıcı çalışma. Yerel uygulama motorları. Doğrulanmış dosya
aktarımları.**

Açık kaynaklı ArtCraft **Craft App Suite** için bir Claude Code ve Codex
eklentisi: tek bir `craft` Skill'i, on altı yerel, başsız (headless) Craft MCP
uygulamasını (fotoğraf, vektör, video, RAW, PDF, mizanpaj, hesap tablosu, belge,
sunum, CAD, ses, hareketli grafik, arayüz tasarımı, prosedürel malzeme, 3D doku
boyama ve 2D animasyon) hazırlanmış kopyalar ve doğrulanmış dışa aktarımlar
üzerinden yönetir.

[![Latest release](https://img.shields.io/github/v/release/devsolux/storytold)](https://github.com/devsolux/storytold/releases/latest)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) · [Deutsch](README.DE.md) · **Türkçe**

> **Teşekkürler, ArtCraft ekibi!** Storytold, [ArtCraft](https://getartcraft.com/)
> ekibinin ücretsiz ve açık kaynaklı yazılım olarak yayımladığı Craft App Suite
> üzerine kuruludur: her biri sıfırdan yazılmış on altı yaratıcı uygulama. Bu
> cömertlik için minnettarız. Onların emeği olmasaydı bu entegrasyon var
> olmazdı.
>
> ❤️ **ArtCraft ekibi** 💚

## Storytold Video Studio

[Storytold Video Studio](https://github.com/devsolux/storytold-video-studio), video
prodüksiyonu için tamamlayıcı projedir. Yapay zekâ host'unuz (Claude Code, Codex
ve diğerleri) yönetmen rolünü üstlenir: bir brifingi onaylanmış bir plana
dönüştürür ve yerel Craft uygulamalarını doğrudan MCP bağlantıları üzerinden
yönetir; düzenlenebilir zaman çizelgesi ve son dışa aktarım FilmCraft'tadır.
Video Studio, Storytold'un incelenmiş uygulama kataloğunu ve başlatma kurallarını
devralır, kurulu her CLI'yi SHA-256 değeriyle tanır ve bir uygulamanın döndürdüğü
her dosyayı doğrular; hiçbir uygulamayı kendisi kurmaz veya kaydetmez. İhtiyacınız
olan uygulamaları Storytold'un `setup` komutuyla kurup kaydedin, ardından Video
Studio'nun [hızlı başlangıç](https://github.com/devsolux/storytold-video-studio#quick-start) adımlarını izleyin.

## İçindekiler

- [Genel bakış](#genel-bakış)
- [Hızlı başlangıç](#hızlı-başlangıç)
- [Kurulum](#kurulum)
- [Craft App Suite uygulamaları](#craft-app-suite-uygulamaları)
- [Yerel uygulamaların kurulumu](#yerel-uygulamaların-kurulumu)
- [Güncelleme ve kaldırma](#güncelleme-ve-kaldırma)
- [Neler nerede](#neler-nerede)
- [Güvenli çalışma](#güvenli-çalışma)
- [Geliştirme](#geliştirme)
- [Doğrulama durumu](#doğrulama-durumu)
- [Depo haritası](#depo-haritası)
- [Lisans ve bağlılık](#lisans-ve-bağlılık)

## Genel bakış

Storytold, Devsolux'un on altı mevcut Craft CLI MCP sunucusu için yerel
entegrasyon kitidir. Küçük bir `craft` Skill'i host'u yönlendirir; her uygulama
kendi şemalarını, düzenleme durumunu, render ve kaydetme davranışını korur.
Deterministik yardımcılar CLI'leri yalnızca açık komutla kurar ve sabitler,
dosyaları hazırlar, kanıta bağlı yapılandırma üretir ve yapıtları belirtilen
sınırlar içinde doğrular.

```text
Kullanıcı + Claude Code / yerel Codex
           │  tek craft Skill'i; yerel araç keşfi ve onaylar
           ├── stdio ── PhotoCraft, VectorCraft, FilmCraft, LightCraft
           ├── stdio ── PdfCraft, EffectCraft, DesignCraft, GridCraft
           ├── stdio ── WordCraft, DeckCraft, CADCraft, SoundCraft
           └── stdio ── FigCraft, MaterialCraft, TextureCraft, AniCraft
                                │
                      yerel motorlar → kalıcı dosyalar
```

**Ne olduğu**

- Tek bir yönlendirici Skill, gerektiğinde yüklenen on altı uygulama kartı ve iki
  iş akışı rehberi.
- Uygulama ve host başına bir tane olmak üzere on altı doğrudan, yerel stdio MCP
  kaydı.
- Craft CLI'lerini kuran, doğrulayan, sabitleyen, yoklayan ve kaydeden, yalnızca
  standart kütüphaneyle yazılmış bir Python CLI'si (`storytold.py`); ama yalnızca
  siz çalıştırdığınızda.

**Ne olmadığı**

- Ağ geçidi MCP sunucusu, arka plan hizmeti (daemon), yönlendirici ya da ikinci
  bir yapay zekâ ajanı yoktur.
- Pakete dahil ikili dosya yoktur: eklentiyi kurmak rehberi, gözden geçirilmiş
  sürüm manifestini ve pasif şablonları ekler; asla çalıştırılabilir dosya, izin
  ya da çalışan MCP süreci eklemez.
- Uzak bir ChatGPT bağlayıcısı değildir. Yerel Codex desteği ek bir paketleme ve
  yapılandırma uyarlamasıdır.
- Bir işletim sistemi sanal alanı (sandbox) değildir. Bkz.
  [Güvenli çalışma](#güvenli-çalışma) ve [SECURITY.md](SECURITY.md).

## Hızlı başlangıç

**1. Eklentiyi host'unuza kurun:** [Claude Code](#claude-code),
[Codex CLI](#codex-cli), [Antigravity CLI](#antigravity-cli),
[DeepSeek Harness Desktop](#deepseek-harness-desktop) ya da
[başka bir host](#diğer-hostlar). [Kurulum](#kurulum) her host'un adımlarını
verir.

**2. Yerel uygulamaları kurun.** Bir klondan ya da kurulu eklenti dizininden
(`~/.claude` veya `~/.codex` altında
`<home>/plugins/cache/devsolux-storytold/storytold/<version>/`) tek bir
uygulamayı ya da on altısını birden kurun:

```bash
python3 storytold.py setup --app photocraft
```

```bash
python3 storytold.py setup --all --acknowledge-unconfined
```

**3. Yeni bir host oturumu başlatın** ve `craft` Skill'ini kullanın: Claude
Code'da `/storytold:craft`, Codex'te Skill seçicisinden `storytold:craft`, başka
yerlerde ise host'un [Kurulum](#kurulum) altındaki bölümünün anlattığı gibi.

`python3 storytold.py doctor` her uygulama için bulduğu masaüstü uygulamasını,
CLI'yi ve host kaydını bildirir ve eksik olan her şey için tam `setup` komutunu,
sabitlenen sürümün gerisinde kalan bir kurulum (`registered_outdated`) için de
`setup --upgrade` komutunu yazdırır; bir sunucu bağlı değilken Skill aynı komutu
sohbette önerir.

## Kurulum

Storytold herkese açık
[devsolux/storytold](https://github.com/devsolux/storytold) deposundan kurulur:
eklenti `storytold`, pazar yeri `devsolux-storytold`, üretilen çalışma zamanı
`plugins/storytold/`. Bu çalışma zamanı depoya işlenmiştir; bu yüzden hiçbir
host kurulum sırasında bir şey derlemez. Host'lar sabit bir sırayla
listelenir; kendinizinkini seçin, hiçbiri bir diğerine bağlı değildir. Eklenti
`craft` Skill'ini, başvuru belgelerini ve sürüm manifestini ekler; asla Craft
ikili dosyalarını, MCP sunucularını ya da izinleri eklemez. `setup` Craft
CLI'lerini kurar ve yalnızca Claude Code ile Codex'e kaydeder
([Yerel uygulamaların kurulumu](#yerel-uygulamaların-kurulumu)). Her host'un
paketleme ve kurulum kaynakları [kaynak defterinde](docs/source-ledger.md)
kayıtlıdır.

### Claude Code

Claude Code CLI gerekir; `claude plugin validate --strict` en son Claude Code
2.1.282 ile geçti. Claude Code **plugin@marketplace** biçimini kullanır ve
kullanıcı kapsamında kurar:

```bash
claude plugin marketplace add https://github.com/devsolux/storytold
claude plugin install storytold@devsolux-storytold
```

Yeni bir oturum başlatın; Skill `/storytold:craft` adını taşır. Güncellemek,
ardından kaldırmak için:

```bash
claude plugin marketplace update devsolux-storytold
claude plugin update storytold@devsolux-storytold
```

```bash
claude plugin uninstall storytold@devsolux-storytold
```

Bir kaynak kopyasında `make install-claude-local` bunun yerine yerel pazar
yerini kurar.

### Codex CLI

`codex plugin` pazar yerlerini destekleyen bir Codex CLI gerekir. Codex de
**plugin@marketplace** biçimini kullanır:

```bash
codex plugin marketplace add devsolux/storytold
codex plugin add storytold@devsolux-storytold
```

Yeni bir oturum başlatın ve Skill seçicisinden `storytold:craft`'ı seçin.
Codex'te `plugin update` yoktur: `marketplace upgrade` Git anlık görüntüsünü
yeniler, `plugin add` yeniden çalıştırıldığında yeni sürümü oradan kurar.
Güncellemek, ardından kaldırmak için:

```bash
codex plugin marketplace upgrade devsolux-storytold
codex plugin add storytold@devsolux-storytold
```

```bash
codex plugin remove storytold@devsolux-storytold
```

Bir kaynak kopyasında `make install-codex-local` bunun yerine yerel pazar
yerini kurar.

### Antigravity CLI

Antigravity CLI 1.5.9 ya da daha yenisi gerekir; Agent Plugins 1.0.0 paketlerini
okuyan ilk CLI sürümü budur. CLI'yi
[Antigravity'nin başlangıç sayfasından](https://antigravity.google/docs/getting-started/?tab=cli)
kurun. Antigravity taşınabilir `plugin.json` dosyasını okur: Dosyadaki
`$schema`, Agent Plugins anlamını seçer ve Skill `skills/craft/` klasöründen
yüklenir. Storytold, bu manifestten öncelikli olacak bir `.antigravity-plugin/`
katmanı taşımaz. `agy plugin install` bir GitHub URL'sini yalnızca eklenti
deponun kökündeyse kabul eder; Storytold'unki `plugins/storytold/` içindedir, bu
yüzden bir klondan kurun:

```bash
git clone https://github.com/devsolux/storytold.git
agy plugin validate --strict "$PWD/storytold/plugins/storytold"
agy plugin install "$PWD/storytold/plugins/storytold"
```

`--strict`, hataların yanı sıra uyarılarda da başarısız olur. Katman olmadığı
için uyarı verilecek gölgelenmiş bir manifest yoktur; Antigravity'nin eklentideki
başka host'lara ait dosyalar (`.claude-plugin/`, `.cursor-plugin/`,
`package.json`, `cordis.patch.yml`) için de uyarı verip vermediği belgelenmemiştir
ve komut henüz çalıştırılmadı. `--strict` olmadan `agy plugin validate` yine her
hatada başarısız olur. Eklenti kullanıcı kapsamında,
`~/.gemini/config/plugins/storytold/` altına kurulur; `agy plugin list` onu
gösterir, `agy plugin list --json` ise tek bir Skill, `craft`, ve hiçbir MCP
sunucusu, ajan, kural ya da kanca bildirmemelidir. Antigravity eklentiyi logosuz
olarak `storytold` adıyla listeler: Bunlar katmanın alanlarıydı ve taşınabilir
manifestte karşılıkları yoktur. Antigravity bir güncelleme komutu belgelemez:
klonu güncelleyin, `agy plugin uninstall storytold` çalıştırın ve yeniden kurun.
Bir kaynak kopyasında `make install-antigravity-local` aynı kurulumu yapar.
`setup` sunucuları Antigravity'ye kaydetmez; her birini `agy mcp add` ile
kendiniz ekleyin, komutu ve argümanları `config/portable.mcp.example.json`
dosyasından, yolları da `setup --list` çıktısından alın. Henüz hiçbir
Antigravity host'u Storytold'u doğrulamadı ya da yüklemedi.

### DeepSeek Harness Desktop

[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (DSH)
Desktop, [sürümler sayfasından](https://github.com/deepseek-ai/deepseek-harness/releases)
edinilir ve eklentileri npm *paketleri* (bundle) olarak kendi `desktop`
profiline kurar. Üretilen `plugins/storytold/` böyle bir pakettir: `package.json`
dosyası tek bir yama katmanı, `cordis.patch.yml`, bildirir; bu katman paketteki
`skills/` klasörünü DSH'nin kendi dosya sistemi Skill sağlayıcısıyla bağlar.
Kod, kurulum betiği ya da bağımlılık içermez. DSH 0.2.2-rc.5 ya da daha yenisi,
0.3.x sürümlerine kadar, gerekir (`engines.dsh` değeri `>=0.2.2-rc.5 <0.4.0-0`);
DSH başka her sürümde onu reddeder. Şimdiye kadarki her DSH sürümü bir GitHub
ön sürümüdür; 0.3.0-rc.1 ve 0.3.0-rc.2 kaynak kodda okundu. 1.6.11 sürümüne
eklenen paket hâlâ `<0.3.0-0` bildirir; bu yüzden DSH 0.3.0 onu eklerken
reddeder ve başlangıçta atlar. DSH 0.3.0'da paketi aşağıda gösterildiği gibi bir
klondan derleyin.

1.6.11'den bu yana her [sürüm](https://github.com/devsolux/storytold/releases/latest) kendi kendine yeten paketi,
`storytold-<version>-dsh.tgz` dosyasını, sağlama toplamı dosyasıyla birlikte
taşır. İkisini aynı klasöre indirin ve arşivi orada denetleyin:

```bash
shasum -a 256 -c storytold-<version>-dsh.tgz.sha256
```

Linux'ta `sha256sum -c` aynısını yapar. Ya da aynı baytları Python 3.11 ya da
daha yenisiyle bir klondan derleyin; son komut arşivin mutlak yolunu yazdırır:

```bash
git clone https://github.com/devsolux/storytold.git
cd storytold
python3 scripts/build.py dsh
```

Desktop'ta **Plugins** sayfasını açın, **Add plugin**'i seçin, arşivin mutlak
yolunu girin ve kurun. Ardından **Installed** listesinde `storytold` görünür; sayfası tek bir
satır, `storytold-skills`, gösterir. Yeni bir oturum başlatın ve Skill
kataloğunun `craft`'ı listelediğini denetleyin. Derlemeden kurmak için bunun
yerine klondaki `plugins/storytold` dizininin mutlak yolunu girin; DSH bu durumda
klonu bağlar, bu yüzden klonu yerinde tutun.

Desktop ile gelen `dsh` komutu, Desktop'ın kendi README dosyasında
belgelendiği gibi aynı profili yönetir: Desktop'ı bir kez başlatın, tamamen
kapatın,
`dsh plugin --profile desktop add /mutlak/yol/storytold-<version>-dsh.tgz`
komutunu çalıştırın ve Desktop'ı yeniden açın. Güncellemek için daha yeni arşivi
indirin ya da derleyin, paketi kaldırın ve yeni arşivi ekleyin; DSH zaten
kurulu bir paketin eklenmesini reddeder.
Kaldırmak için **Plugins** sayfasında `storytold`'u kaldırın ya da Desktop
kapalıyken `dsh plugin --profile desktop remove storytold` çalıştırın.

Paket profil başına kurulur ve sağlayıcısı yalnızca paketin `skills/`
klasörünü, paketle gelen Skill'lerin sırasında okur: `.dsh/skills/`,
`.agents/skills/`, `~/.dsh/skills/` ya da `~/.agents/skills/` içindeki `craft`
adlı bir proje ya da kullanıcı Skill'i önceliklidir. DSH 0.3.0'da araçlarını
uzak bir yürütme host'unda çalıştıran ve host değiştirmesi kapalı olan bir oturum
hiçbir yerel Skill kökünü, bunu da, görmez. Bu depoyu bir DSH çalışma
alanı olarak açmak Skill'i keşfetmez, çünkü Skill `skills/` içindedir. `setup`
Craft MCP sunucularını DSH'ye kaydetmez, DSH varsayılan olarak hiçbir MCP
sunucusunu etkinleştirmez ve bu paket de hiçbirini eklemez. DSH CLI aynı paketi
kendi ayrı profillerine `dsh plugin --profile <profil> add <mutlak yol>` ile
kurar; ardından `dsh --profile <profil> --dump-config` paketin `storytold`
katmanını gösterir (döküm seçenekleri `desktop` profilini reddeder). DSH
0.2.2-rc.5 ve 0.3.0-rc.1 yamayı salt okunur biçimde birleştirdi; henüz hiçbir DSH
host'u paketi kurmadı ya da yüklemedi.

### Diğer host'lar

**GitHub Copilot CLI** aynı taşınabilir `plugin.json` dosyasını okur; bu dosya
diğer manifest konumlarından önceliklidir. `.claude-plugin/marketplace.json`
içindeki Claude kataloğunu da okuduğu için o da **plugin@marketplace** biçimini
kullanır:

```bash
copilot plugin marketplace add devsolux/storytold
copilot plugin install storytold@devsolux-storytold
```

`copilot plugin list` eklentiyi gösterir, `copilot plugin update storytold`
günceller, `copilot plugin uninstall storytold` kaldırır. Bu komutlar GitHub'ın
[CLI eklenti başvurusuna](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)
dayanır; henüz hiçbir Copilot CLI bunları çalıştırmadı.

**VS Code**, GitHub Copilot ile aynı taşınabilir eklentiyi bir klasörden kurar;
bunun için Copilot harness'ı ve etkin ajan eklentileri
(`chat.plugins.enabled`) gerekir. Depoyu klonlayın, Komut Paleti'nden
**Chat: Install Plugin from Source** komutunu çalıştırın ve klondaki
`plugins/storytold` klasörünün mutlak yolunu girin. Plugins sayfası ardından
`storytold`'u listeler; yeni bir Copilot oturumunda Skill `/storytold:craft`
olur. Kaldırmak için eklentiyi Plugins sayfasında açıp **Uninstall**'ı seçin.
VS Code'un
[ajan eklentileri belgeleri](https://code.visualstudio.com/docs/agent-customization/agent-plugins)
pazar yerlerinin okuduğu katalog dosyalarını adlandırmaz; bu yüzden burada bir
pazar yeri yolu verilmez ve klasörden kurulumun kopyalanıp kopyalanmadığı ya da
bağlantı olarak mı eklendiği belgelenmemiştir. Depo artık
`.vscode/settings.json` taşımaz: Bu dosyadaki `chat.agentSkillsLocations`
eşlemesi kullanımdan kaldırılmıştır ve yalnızca VS Code'un Şubat 2027'de
kaldırılacak Local harness'ına ulaşıyordu. VS Code'da çalıştırılmadı.

**Eklenti ZIP'i.** Her GitHub sürümü `storytold-<version>-plugin.zip` dosyasını
`.sha256` dosyasıyla birlikte ekler; `make dist` aynı ZIP'i o sürümün commit'inin
bir klonundan oluşturur ve ardından geri okur. Açıldığında ZIP, `plugins/storytold`
klasörünün kendisidir: iki manifest de kökündedir ve saran bir klasör yoktur. Bu
yüzden klasörden kuran bir ana uygulama (Antigravity, VS Code), klonun
`plugins/storytold` klasörü yerine açılmış klasörü alır. Açmadan önce sağlama
toplamını karşılaştırın.

**Cursor** `.cursor-plugin/plugin.json` ve `.cursor-plugin/marketplace.json`
dosyalarını, **Windsurf** ise çalışma alanı olarak açılan bir kaynak kopyasını
aynı `craft` Skill'ine yönlendiren `.windsurf/rules/craft.md` ve
`.windsurf/workflows/craft.md` dosyalarını değişmeden korur. Bunların
güncellenmesi engellenmiştir: Cursor'ın belge adresleri `docs.grok.com`'a,
Windsurf'ünkiler `docs.devin.ai`'ye yönlendiriyor; bu yüzden iki ürünün de güncel
biçimi okunamadı ve hiçbir Cursor ya da Windsurf host'u bu dosyaları yüklemedi.

`setup` Craft MCP sunucularını yalnızca Claude Code ve Codex'e kaydeder; başka
yerlerde bir sunucuyu `config/portable.mcp.example.json` dosyasını şablon
alarak kendiniz kaydedin.

`.gemini/` bir eklenti kurulumu değildir: Bu depo için Gemini Code Assist pull
request incelemesini yapılandırır ve yalnızca o GitHub uygulamasının kurulu
olduğu yerde etkili olur.

## Craft App Suite uygulamaları

ArtCraft Launcher, **Craft App Suite**'i kurar: [ArtCraft](https://getartcraft.com/)
ekibinin her biri Rust ile sıfırdan yazılmış, her biri tek başına
kullanılabilen ücretsiz ve açık kaynaklı yaratıcı araçları. **Dosya erişimi**
sütunu, Storytold'un her uygulamanın MCP sunucusunu nasıl başlattığını gösterir.

| | Uygulama | Ne için | Dosya erişimi | Kod | Daha fazlası |
|:-:|---|---|---|---|---|
| <img src="https://raw.githubusercontent.com/storytold/photocraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.photocraft.png" alt="" width="32" height="32"> | **PhotoCraft** | Görüntü düzenleme: katmanlar, maskeler, yazı ve gerçek PSD dosyaları | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/photocraft) | [Web sitesi](https://getartcraft.com/apps/photocraft) |
| <img src="https://raw.githubusercontent.com/storytold/vectorcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.vectorcraft.png" alt="" width="32" height="32"> | **VectorCraft** | Vektör illüstrasyon | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/vectorcraft) | [Web sitesi](https://getartcraft.com/apps/vectorcraft) |
| <img src="https://raw.githubusercontent.com/storytold/filmcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.filmcraft.png" alt="" width="32" height="32"> | **FilmCraft** | Video kurgu, renk ve ses | Kullanıcı geneli | [GitHub](https://github.com/storytold/filmcraft) | [Web sitesi](https://getartcraft.com/apps/filmcraft) |
| <img src="https://raw.githubusercontent.com/storytold/lightcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.lightcraft.png" alt="" width="32" height="32"> | **LightCraft** | Fotoğraf kütüphanesi ve RAW geliştirme | Kullanıcı geneli | [GitHub](https://github.com/storytold/lightcraft) | [Web sitesi](https://getartcraft.com/apps/lightcraft) |
| <img src="https://raw.githubusercontent.com/storytold/pdfcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.pdfcraft.png" alt="" width="32" height="32"> | **PdfCraft** | PDF okuma, düzenleme ve koruma | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/pdfcraft) | [Web sitesi](https://getartcraft.com/apps/pdfcraft) |
| <img src="https://raw.githubusercontent.com/storytold/effectcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.effectcraft.png" alt="" width="32" height="32"> | **EffectCraft** | Hareketli grafik ve görsel efektler | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/effectcraft) | [Web sitesi](https://getartcraft.com/apps/effectcraft) |
| <img src="https://raw.githubusercontent.com/storytold/designcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.designcraft.png" alt="" width="32" height="32"> | **DesignCraft** | Sayfa mizanpajı ve yayıncılık | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/designcraft) | [Web sitesi](https://getartcraft.com/apps/designcraft) |
| <img src="https://raw.githubusercontent.com/storytold/gridcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.gridcraft.png" alt="" width="32" height="32"> | **GridCraft** | Hesap tabloları ve veri | Kullanıcı geneli | [GitHub](https://github.com/storytold/gridcraft) | [Web sitesi](https://getartcraft.com/apps/gridcraft) |
| <img src="https://raw.githubusercontent.com/storytold/wordcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.wordcraft.png" alt="" width="32" height="32"> | **WordCraft** | Kelime işlem ve belgeler | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/wordcraft) | [Web sitesi](https://getartcraft.com/apps/wordcraft) |
| <img src="https://raw.githubusercontent.com/storytold/deckcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.deckcraft.png" alt="" width="32" height="32"> | **DeckCraft** | Sunumlar ve slaytlar | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/deckcraft) | [Web sitesi](https://getartcraft.com/apps/deckcraft) |
| <img src="https://raw.githubusercontent.com/storytold/cadcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.cadcraft.png" alt="" width="32" height="32"> | **CADCraft** | Bilgisayar destekli tasarım (CAD) | Kullanıcı geneli | [GitHub](https://github.com/storytold/cadcraft) | [Web sitesi](https://getartcraft.com/apps/cadcraft) |
| <img src="https://raw.githubusercontent.com/storytold/soundcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.soundcraft.png" alt="" width="32" height="32"> | **SoundCraft** | Ses kaydı ve düzenleme | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/soundcraft) | [Web sitesi](https://getartcraft.com/apps/soundcraft) |
| <img src="https://raw.githubusercontent.com/storytold/figcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.figcraft.png" alt="" width="32" height="32"> | **FigCraft** | Arayüz tasarımı ve prototipleme | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/figcraft) | [Web sitesi](https://getartcraft.com/apps/figcraft) |
| <img src="https://raw.githubusercontent.com/storytold/materialcraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.materialcraft.png" alt="" width="32" height="32"> | **MaterialCraft** | Düğüm grafikleriyle prosedürel PBR malzemeleri | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/materialcraft) | [Web sitesi](https://getartcraft.com/apps/materialcraft) |
| <img src="https://raw.githubusercontent.com/storytold/texturecraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.texturecraft.png" alt="" width="32" height="32"> | **TextureCraft** | 3D doku boyama, pişirme ve PBR dışa aktarımı | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/texturecraft) | [Web sitesi](https://getartcraft.com/apps/texturecraft) |
| <img src="https://raw.githubusercontent.com/storytold/anicraft/main/assets/app-icon/hicolor/64x64/apps/ai.storyteller.anicraft.png" alt="" width="32" height="32"> | **AniCraft** | 2D vektör animasyonu: zaman çizelgeleri, anahtar kareler ve ara geçişler | Okuma/yazma kökleri | [GitHub](https://github.com/storytold/anicraft) | [Web sitesi](https://getartcraft.com/apps/anicraft) |

- **Okuma/yazma kökleri** (on iki uygulama): çalışma alanını okumalarına ve
  yalnızca onun `outputs/` dizinine yazmalarına izin veren yerel kök
  bayraklarıyla başlatılır. PdfCraft ayrıca çalışma alanındaki tek `--root`
  kökünü korur; ikisi birlikte geçerlidir. TextureCraft bir `.mcraft` paketi
  yüklerken bu köklerin dışında `materialcraft-cli` başlatır; MaterialCraft
  bir paketi açarken örneklediği `.sbs` dosyalarını nerede olurlarsa olsunlar
  okur. AniCraft video dışa ve içe aktarımı için köklerin dışında `ffmpeg`
  başlatır.
- **Kullanıcı geneli** (dört uygulama): dosya kökü bayrağı olmadan başlatılır,
  bu yüzden işletim sistemi kullanıcınızın erişebildiği her şeyi okuyup
  yazabilir. `setup` bunları yalnızca `--acknowledge-unconfined` ile kurar ve
  kaydeder; onları hassas olmayan işler için kullanın ya da işletim sistemi
  yalıtımı altında çalıştırın.

## Yerel uygulamaların kurulumu

Her uygulamanın MCP sunucusu kendi CLI'sidir: `<app>-cli`. Ne eklenti ne de
masaüstü uygulaması onu sağlar ya da kaydeder; kurulana kadar Skill,
uygulamanın yerel araçlarının bağlı olmadığını haklı olarak bildirir. `setup`,
macOS (universal), Linux x86_64 ve Windows x64'ü destekler ve Python 3.11+
gerektirir.

### `setup` ne yapar

Seçilen her uygulama için `setup` şu adımları izler:

1. Platformunuz için [`config/releases.json`](config/releases.json) içinde
   sabitlenmiş arşivi (macOS CLI zip'i, Linux tarball'ı ya da Windows
   taşınabilir zip'i) indirir.
2. Onu bu manifeste **ve** sürümün kendi `SHA256SUMS.txt` dosyasına karşı
   denetler, ardından içinden yalnızca tek `<app>-cli` dosyasını çıkarır.
3. Kaynağını doğrular (bkz. [Kaynak doğrulama](#kaynak-doğrulama)).
4. Adayı etkin kurulumun yanında hazırlar ve ona karşı preflight'ı ve resmi MCP
   SDK yoklamasını çalıştırır: initialize, tools/list ve tek bir salt okunur
   çağrı.
5. Ancak ondan sonra onu `~/.local/opt/craft/bin` konumuna (Windows'ta
   `%LOCALAPPDATA%\Storytold\craft\bin`) yükseltir ve ikili dosyanın özetini
   özel bir kilide sabitler.
6. Sunucuyu PATH'teki her host CLI'sine kaydeder (`codex mcp add`,
   `claude mcp add --scope user`).

Herhangi bir adımda başarısız olan bir aday, önceki ikili dosyayı,
sabitlemesini ve kayıtları olduğu gibi bırakır; dosya değiştirme ile kilidin
yeniden yazılması arasında kesilen bir yükseltmeyi bir sonraki çalıştırma
tutarlı duruma getirir. `setup`'ı yeniden çalıştırmak idempotenttir: kurulu
ikili dosyası sabitlemesiyle ve manifestle eşleşen bir uygulama atlanır,
eşleşen bir kayıt korunur. Siz çağırmadıkça hiçbir şey çalışmaz. Ardından yeni
bir host oturumu başlatın.

### Seçenekler

| Seçenek | Etkisi |
|---|---|
| `--app <app>` / `--all` | Tek bir uygulamayı (tekrarlanabilir) ya da on altısının tamamını seçer. |
| `--acknowledge-unconfined` | Kullanıcı genelindeki dört uygulamayı da kurar ve kaydeder. Yalıtım kanıtı değildir. |
| `--host {codex,claude}` | Yalnızca belirtilen host'a kaydeder (varsayılan: PATH'teki her host CLI'si); PATH'te olmayan belirtilmiş bir host çalıştırmayı başarısız kılar. |
| `--dry-run` | Gerçek bir çalıştırmanın her uygulama için ne yapacağını (`keep`, `install`, `upgrade`, `skip` veya `refuse`, yalnızca gerektiğinde indirme, her kayıt) ve başarılı olup olmayacağını (olmayacaksa çıkış kodu 1) ya da `--remove` ile birlikte tam olarak neyin kaldırılacağını önizler. Hiçbir şeyi değiştirmez. |
| `--list` | Manifest, kurulum, sabitleme ve kayıt durumunu ve kullanılan yolları gösterir. |
| `--upgrade` | Sabitlemesi değişen bir uygulamayı manifest sürümüne taşır. |
| `--replace` | Başka bir yere işaret eden aynı adlı sunucuyu yeniden kaydeder; yenisi eklenemezse eski kayıt geri getirilir. |
| `--remove` | Yalnızca `setup`'ın kendi yazdığı kullanıcı kapsamı kayıtlarını (aynı komut ve argümanlar, uygulama hâlâ sabitlenmiş) kaldırır ve yalnızca baytları kilitle eşleşen ve hiçbir host'ta kalan bir kaydın artık başlatmadığı bir ikili dosyayı siler; geri kalan her şey raporlanır ve korunur. |
| `--skip-probe` | İkili dosyayı çalıştırmadan kaydeder ve bunu belirtir. |
| `--trust-upstream-sums` | Linux/Windows: Sigstore paketi ya da cosign yokken yalnızca manifest ve `SHA256SUMS.txt` ile ilerler; bu, kilide kaydedilir. |

`python3 storytold.py setup --help` kalan yol ve zaman aşımı geçersiz
kılmalarını listeler. Diğer platformlar, ağdan yalıtılmış makineler ve özel
sabitlemeler [işletim](docs/operations.md) belgesindeki elle yapılan zinciri
kullanır: indirme, kilit, `preflight`, `probe`, `configure`, kayıt.

### Kaynak doğrulama

macOS'ta ikili dosya ArtCraft ekibi tarafından Apple noterliğinden geçirilmiş
olmalıdır. Upstream, Linux ve Windows derlemelerini kod imzalamaz; bu yüzden
[sürüm iş akışı](.github/workflows/releases.yml) sabitlenmiş her CLI'yi kendi
GitHub kimliğiyle, anahtarsız olarak [Sigstore cosign](https://docs.sigstore.dev/)
ile imzalar ve paketleri [`config/signatures.json`](config/signatures.json)
dosyasına işler. Linux ve Windows'ta `setup` kurmadan önce bu paketi
`cosign verify-blob` ile doğrular (önce cosign'ı kurun); cosign varsa macOS da
doğrular. Bir sürümün paketi olmadığında ya da cosign yokken
`--trust-upstream-sums` yalnızca manifest ve `SHA256SUMS.txt` ile ilerler ve
bunu kilide yazar.

### İsteğe bağlı sürüm yenileme

`make github-run-workflow` sürüm iş akışını başlatır. İş akışının bir
zamanlaması yoktur; yeni Craft sürümleri Storytold'a yalnızca işletmeci onu
çalıştırdığında ulaşır. İş akışı her uygulamanın son sürümünü denetler,
manifesti yeniden yazar, yeni CLI'leri imzalar, eklentiyi yeniden derler,
denetimleri ve gerçek `setup`'ı Linux, Windows ve macOS runner'larında
çalıştırır ve inceleme için `bot/releases` üzerinde tek bir çekme isteği açar
(yeşil çalıştırmaları otomatik birleştirmek için depo değişkeni
`STORYTOLD_AUTO_MERGE=true` olarak ayarlanır). Bir sabitlemeyi taşıyan
çalıştırma ayrıca Storytold'un yama sürümünü artırır ve o sürümün değişiklik
günlüğü bölümünü yazar; birleştirme `v<version>` GitHub sürümünü, birleştirilen
commit'ten derlenen eklenti ZIP'i, kaynak ZIP'i ve DeepSeek Harness arşiviyle
birlikte yayımlar. Kullanıcılar yeni sabitlemeleri bir sonraki eklenti
güncellemesiyle alır.

## Güncelleme ve kaldırma

### Güncelleme

Güncelleme iki adımdan oluşur. Önce eklentiyi host'unuzun [Kurulum](#kurulum)
altındaki komutlarıyla güncelleyin. Bir eklenti güncellemesi Skill'i, belgeleri ve yenilenmiş sürüm manifestini getirir;
kurulu CLI'lere ve host kayıtlarına asla dokunmaz ve eklenti dizini artık yeni
sürüm numarasını taşır.

Ardından Craft CLI'lerini ilerletin. `--list` hangi sabitlemelerin değiştiğini
gösterir (`manifest_commit_pinned: false`); `--all --upgrade` yalnızca o
uygulamaları yeniden indirir, doğrular ve yeniden yoklar, kayıtları olduğu gibi
bırakır:

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --list
```

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --all --upgrade --acknowledge-unconfined
```

Bir sürüm bir uygulamanın başlatma argümanlarını değiştirdiğinde (1.5.0'da
WordCraft'ın, 1.5.2'de SoundCraft'ın, 1.5.4'te DeckCraft, DesignCraft,
FigCraft ve PdfCraft'ın kök bayrakları; 1.6.12'den sonra FigCraft, PhotoCraft,
TextureCraft, WordCraft, MaterialCraft ve LightCraft için `--headless`),
farklı kaydın yeniden yazılması için `--replace` ekleyin; o olmadan `setup`
farkı yalnızca bildirir ve kaydı olduğu gibi bırakır. SoundCraft köklerine
yalnızca 0.7.0'dan itibaren uyar; bu yüzden daha eski bir kurulu SoundCraft,
`setup --app soundcraft --upgrade --replace` onu güncelleyene kadar reddedilir.
Bayrakları reddeden 0.8.0 öncesi DeckCraft, 0.9.0 öncesi DesignCraft, 0.7.0
öncesi FigCraft ve 0.9.0 öncesi PdfCraft için de, `--headless` bayrağını
reddeden 0.19.0 öncesi FigCraft, 0.24.0 öncesi PhotoCraft, 0.7.0 öncesi
TextureCraft, 0.20.2 öncesi WordCraft ve 0.5.0 öncesi MaterialCraft için de
aynısı geçerlidir. 0.3.0 öncesi AniCraft, eski SoundCraft gibi kök bayraklarını
yok sayar; 0.3.0 sonrası bir AniCraft ise düz `mcp` çağrısını açık pencereye
yönlendirebilir. Bu yüzden, incelenmiş bir katalog değişikliği onu `--headless`
ile başlatana kadar yalnızca 0.3.0 kabul edilir. FilmCraft, PdfCraft,
EffectCraft, GridCraft, DesignCraft ve CADCraft da aynı nedenle mevcut
sürümlerinde tutulur: bu değişiklik onlar için de yapılana kadar daha yeni bir
sürüm reddedilir.

### Kaldırma

```bash
python3 ~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/storytold.py setup --remove --all
```

Ardından eklentiyi host'unuzun [Kurulum](#kurulum) altındaki komutuyla kaldırın.
`setup --remove --all` önce Storytold'un yönettiği on altı CLI'nin kaydını
kaldırır, ikili dosyaları ve sabitlemeleri siler. Çalışma alanı ve çıktılar
kalır; kilidin Storytold tarafından kurulduğunu kanıtlayamadığı hiçbir şey de
silinmez. Yalnızca eklentiyi kaldırmak sunucuları kayıtlı ve çalışır durumda
bırakır.

## Neler nerede

Eklenti dizini yalnızca kod, belge ve sürüm manifestini içerir. `setup`
kurduğu her şeyi onun dışında tutar, böylece bir eklenti güncellemesi ya da
kaldırması hiçbir zaman bir CLI'yi silemez, geri alamaz ya da değiştiremez ve
tek bir kurulu kopya her iki host'a da hizmet eder. `python3 storytold.py
setup --list` kullanılan yolları yazdırır.

| Nerede (macOS/Linux) | Windows | Ne | Kim yazar |
|---|---|---|---|
| `~/.codex/plugins/cache/devsolux-storytold/storytold/<version>/`, `~/.claude` altında da aynı | `%USERPROFILE%` altında aynı | Eklenti: `craft` Skill'i, belgeler, `storytold.py`, `config/releases.json`, `config/signatures.json`. İkili dosya yok. | `codex plugin add` / `claude plugin install` |
| `~/.local/opt/craft/bin/` | `%LOCALAPPDATA%\Storytold\craft\bin\` | On altı Craft CLI'si (`photocraft-cli` … `anicraft-cli`, uygulamaya ve platforma göre her biri 9–263 MB). Her iki host da bunları başlatır, örn. `…/cadcraft-cli mcp`. | `setup` |
| `~/.local/state/storytold/` (Linux'ta `$XDG_STATE_HOME/storytold`) | `%LOCALAPPDATA%\Storytold\state\` | Özel durum: `installations.lock.json` (sabitlenmiş özetler), `evidence/` (uygulama başına yoklama makbuzları), `venv/` (yoklama için resmi MCP SDK), `setup.json` (kaydedilen yollar). | `setup` |
| `~/storytold/` | `%USERPROFILE%\storytold\` | Çalışma alanı: `inputs/`, `outputs/` (dışa aktarımlar buraya düşer), `receipts/`. | `setup` oluşturur; uygulamalar `outputs/` dizinini doldurur |
| `~/.codex/config.toml` ve `~/.claude.json` | aynı | Uygulama ve host başına, yukarıdaki mutlak CLI yoluna işaret eden tek bir kullanıcı kapsamlı MCP kaydı. | `codex mcp add`, `claude mcp add --scope user`; `setup` çalıştırır |

Tam Unix başlatma şablonları `config/` altındadır; yalnızca örnektirler, etkin
host yapılandırması değildir. Gerçek yapılandırma üretimi yerel Windows'ta
`.exe` seçer ve ortam değişkeni genişletmesinin her host'ta aynı çalışmasına
güvenmek yerine somut, doğrulanmış yollar yazar. Makineye özgü yapılandırma
paketlerin dışında kalır.

## Güvenli çalışma

Her görev aynı döngüyü izler:

**İncele → hazırlanmış kopya → yerel düzenleme → önizleme → kaydet/dışa aktar
→ yeniden aç/doğrula.**

- **Uygulama kartları.** [On altı uygulama kartı](skills/craft/SKILL.md)
  uygulamaya özgü tuzakları anlatır: VectorCraft'ta başsız seçim, LightCraft
  kütüphane kilitleri, PdfCraft'ta açık kaydetme, DesignCraft UTF-8 bayt
  konumları, GridCraft'ta tipli formüller, FigCraft'ta sayfa birimleri, medya
  zamanlaması ve çevrimdışı uyarıları. Bunlar kaynaktan türetilmiş ipuçlarıdır;
  bağlı ikili dosya geçerli API'yi sağlar.
- **Uygulamalar arası çalışma.** Doğrulanmış dosyaları aktarın, asla başka bir
  sunucunun bellek içi kimliklerini değil. PhotoCraft, DesignCraft için PNG;
  DesignCraft, PdfCraft için PDF dışa aktarabilir. Bir aşama başarısız olursa
  son doğrulanmış yapıtta durun. Evrensel toplu işlem, otomatik yazma yinelemesi
  ya da gizli yedek yol vaat edilmez.
- **Sınırlama.** Kök bayrakları, Skill, yoklama makbuzları ve MCP yapılandırması
  bir işletim sistemi sanal alanı değildir; host'un diğer kabuk ve dosya araçları
  da uygun izinlere ihtiyaç duyar. Ticari kullanım, [kabul](docs/acceptance.md)
  belgesindeki yerel aşamaları ve [SECURITY.md](SECURITY.md) içindeki önlemleri
  gerektirir.

## Geliştirme

Python **3.11+** çekirdek araçları ve testleri çalıştırır; GNU Make isteğe
bağlı bir kolaylıktır. Varsayılan denetimler ve derleme için üçüncü taraf
Python paketi ya da ağ erişimi gerekmez.

```bash
make check
make test
make build
make verify-build
```

| Hedef | Amaç |
|---|---|
| `make help` | Tüm hedefleri listeler; hiçbir şey kurmaz ya da başlatmaz. |
| `make doctor` | Host'ları ya da yerel uygulamaları başlatmadan kurulu yetenekleri bildirir. |
| `make check` | Kaynakları, bağlantıları, kimlikleri, kataloğu, örnekleri ve pasif paketlemeyi doğrular. |
| `make test` | Tüm çekirdek testleri yalıtılmış bir kaynak kopyasında çalıştırır; ağ ya da yerel ikili dosya kullanmaz. |
| `make build` / `make verify-build` | Ortak eklentiyi izin listesindeki kanonik dosyalardan üretir, ardından sapmaya karşı denetler. |
| `make dist` | Kurulabilir eklenti ZIP'ini, `dist/storytold-<version>-plugin.zip`, sağlama toplamıyla oluşturur ve geri okur: bayt bayt commit edilmiş eklenti, iki manifest de kökünde. |
| `make package` / `make source` | Deterministik eklenti ZIP'ini ve eksiksiz kaynak ZIP'ini, her birini sağlama toplamıyla oluşturur. |
| `make package-dsh` | Deterministik DeepSeek Harness paketini, `dist/storytold-<version>-dsh.tgz`, sağlama toplamıyla oluşturur. |
| `make release` | Sıralı denetimler, çekirdek testler ve yeniden üretilebilir paketleme; yayımlama ya da yerel kabul iddiası yoktur. |
| `make ci` | Bu makinede yerel CI: denetimler, çekirdek testler, eklenti sapması, üç paket ve SDK sözleşmesi. |
| `make ci-linux` | Çekirdek test takımını ve paketleri Docker içinde Linux'ta, ağ olmadan, Python 3.11 ve 3.13 ile çalıştırır. |
| `make security` | Git geçmişi üzerinde gitleaks, ağaç ve yoklama kilidi üzerinde trivy, sürüm iş akışı üzerinde actionlint ve zizmor. |
| `make audit` | Sırasıyla `make ci`, `make ci-linux` ve `make security`; `make github-release` bunu etiketlediği commit üzerinde çalıştırır. |
| `make hooks` | Git kancalarını kurar: her commit öncesi `make check`, `make verify-build` ve gitleaks, her push öncesi `make ci` ve `make security`. |
| `make setup` / `make setup-probe` | Yerel bir `.venv` oluşturur; ardından açık bir ağ tercihi olarak özet kilitli resmi MCP SDK'yı (`mcp==2.3.0`) kurar. |
| `make test-sdk` | Gerçek SDK'yı Craft uygulamalarına değil, sentetik bir stdio fikstürüne karşı sınar. |
| `make refresh-releases` / `make sign-releases` | Sürüm iş akışının çalıştırdığı ağ adımları (imzalama cosign gerektirir). |
| `make setup-confined` | Kök sınırlı on iki uygulamayı bu makinede kurar, sabitler, yoklar ve kaydeder. |
| `make clean` | Yalnızca işaretli `.build/` ve `dist/` dizinlerini kaldırır; çalışma alanları ve `.venv` kalır. |

GitHub Actions yalnızca isteğe bağlı sürüm iş akışını çalıştırır: hiçbir iş
akışı bir dal push'unda, pull request'te ya da zamanlamayla başlamaz ve `make
check` böyle bir iş akışını reddeder. Sürekli entegrasyon bunun yerine bakımcının
makinesinde, yukarıdaki hedefler ve git kancaları üzerinden çalışır. Tarayıcılar
(gitleaks, trivy, actionlint, zizmor, pre-commit) ve Docker, bu hedeflerin
kullandığı ama asla kurmadığı yerel araçlardır. Windows yerelde kapsanmaz:
orada `setup`'ı yalnızca sürüm iş akışının doğrulama işi çalıştırır.

Derlemeler ve testler asla commit, push ya da kurulum yapmaz; yalnızca adıyla
çağrılan `make github-*` hedefleri commit ya da push yapar. [Makefile](Makefile)
tüm hedefleri listeler, [CONTRIBUTING.md](CONTRIBUTING.md) katkı kurallarını
açıklar.

## Doğrulama durumu

Çevrimdışı çekirdek testleri, resmi MCP SDK sözleşme testi, sıkı Claude
manifest doğrulaması ve Skill keşfiyle Claude Code ve Codex kurulumu
çalıştırıldı. `setup`, ilk on beş Craft CLI'sinin tümünü macOS, Linux ve Windows
runner'larında kurdu, yokladı ve Sigstore ile doğruladı; tümünü ayrıca bir
geliştirici Mac'inde de. En son eklenen AniCraft, `setup` adımını ve yoklamasını
macOS'ta bir kez geçti. Bu, protokol düzeyinde bir kanıttır, yerel kabul değildir:
[kabul](docs/acceptance.md) belgesindeki aşamaları çalıştırmak işletmeciye
kalır. Henüz hiçbir Antigravity, DeepSeek Harness, Cursor, Copilot, VS Code
ya da Windsurf host'u eklentiyi yüklemedi.
[Doğrulama raporu](docs/verification.md), her sürüm için gerçekten
çalıştırılanları belgesel kanıttan ayırır.

## Depo haritası

| Yol | Sorumluluk |
|---|---|
| `skills/craft/` | Tek yönlendirici Skill, on altı uygulama kartı ve iki iş akışı |
| `config/` | Gözden geçirilmiş başlatma kataloğu, sürüm manifesti ve Sigstore paket deposu, pasif şablonlar, örnek kilit ve ortam |
| `storytold_tools/`, `storytold.py` | Deterministik CLI ve isteğe bağlı kısa ömürlü SDK yoklaması |
| `scripts/`, `Makefile`, `.pre-commit-config.yaml` | Çevrimdışı denetimler, testler, korumalı derlemeler ve paketleme; yerel CI, güvenlik ve git kancası kapıları |
| `tests/` | Çekirdek regresyon testleri, sentetik SDK fikstürü, yerel kabul senaryoları |
| `docs/` | Mimari, işletim, kabul, kaynaklar ve doğrulama |
| `plugins/storytold/` | Üretilen ortak çalışma zamanı ve DeepSeek Harness paketi; taşınabilir, Claude ve Cursor manifestleriyle; asla doğrudan düzenlemeyin |
| `.claude-plugin/`, `.agents/plugins/`, `.cursor-plugin/` | Bu tek çalışma zamanı için Claude Code (Copilot CLI de okur), Codex ve Cursor pazar yerleri |
| `.windsurf/`, `.gemini/` | `craft` Skill'ine Windsurf çalışma alanı yönlendirmeleri; pull request inceleme ayarları |
| `packaging/` | Sürüm, dosya izin listeleri, eklenti README şablonu ve sabitlenmiş Agent Plugins şeması |
| `.github/workflows/` | İsteğe bağlı sürüm yenileme, imzalama ve üç işletim sisteminde doğrulama; CI iş akışı yok |

[Mimari](docs/architecture.md), yerel planın neden eski ağ geçidi
referansından önce geldiğini ve hangi bileşenin neye sahip olduğunu kayda
geçirir.

## Lisans ve bağlılık

[MIT Lisansı](LICENSE) ile yayımlanmıştır. Yerel uygulamalar, SDK'lar, yazı
tipleri ve medya pakete dahil değildir ve kendi lisanslarını korur; bkz.
[lisans bildirimi](LICENSE-NOTICE.md).

Storytold bir Devsolux entegrasyonudur. Upstream `storytold` organizasyonu,
Anthropic ya da OpenAI ile bir bağlılık ya da onay iddia edilmez.
