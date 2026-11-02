# Texnikalar kutubxonasi

Kanvas: 1080×1920, 30 fps. O'lchamlar 1080 kenglik uchun (720 da ×0.667).
Easing: kirish — `easeOutExpo` / `cubic-bezier(0.16,1,0.3,1)`; chiqish — `easeInCubic`; pop — spring (damping 12–15, stiffness 180–220, ozgina overshoot 1.05–1.1).
Kadr soni 30 fps bo'yicha (6 kadr = 0.2 s).

Shriftlar (namunalarga eng yaqin, bepul):
- Qalin sans UPPERCASE (v3): **Inter Display Black / Montserrat ExtraBold**
- Lowercase qalin grotesk (v4): **Unbounded Bold / Clash Display Semibold / Archivo Black**
- Tor condensed UPPERCASE (v5, v3 "CHUNKI"): **Bebas Neue / Anton / Oswald SemiBold**
- Kursiv yozma (v5 "ishlagan"): **Playfair Display Italic** (emotsional subtitr), **Great Vibes** (bezak)
- Kichik izoh qator: shu oilaning Medium/Regular

---

## T1 — Kalit so'z bloki (asosiy texnika)
Tuzilma (yuqoridan pastga):
1. **Pill-teg**: aksent fon, 2-rangli matn, 28–34 px, padding 10×18, radius 10–14, ixtiyoriy ikonka ($, ↗, 👥).
2. **Gigant so'z**: 120–170 px, qalin, oq, harf oralig'i −2%, soya `0 4px 24px rgba(0,0,0,.35)`.
3. **Izoh qatori**: 40–52 px, oq, Medium.
Joylashuv: vertikal markazdan 55–65% pastda (ko'krak/bel), gorizontal markaz. Kenglik ≤ 88%.
Animatsiya:
- v3 usuli: gigant so'z harf oralig'i 60% → −2% (8–10 kadr) + gorizontal motion blur 40 → 0.
- v4 usuli: so'zlar blur 20px→0 + opacity 0→1 + y 30→0, so'zlar orasi 3–4 kadr.
- Pill: scale 0.6→1 spring, gigant so'zdan 4–6 kadr keyin.
- Chiqish: 6 kadr opacity→0 yoki keyingi blok bilan almashtirish (cut).
Ishlatish: har gapdagi 1 kalit so'z. Butun gapni gigant qilma.

## T2 — Bo'lim belgisi
- v3: "#1 mijoz turi" — 34 px, kadr yuqori 18%, chapida 6×44 px aksent chiziq; chiziq avval o'sadi (6 kadr), keyin matn chapdan siljiydi.
- v4: chap-yuqorida 110×110 aksent kvadrat, ichida oq raqam 80 px; scale pop; bo'lim tugaguncha turadi.
- **T2b** "1 2 3" plitkalar: 3 ta kvadrat ketma-ket 4 kadr oraliqda pop, oxirgisi kichikroq.

## T3 — Odam ortidagi gigant matn
- So'z 400–600 px balandlik, tor condensed, oq, kadr yuqori yarmida, odam **ortida** (segmentatsiya maskasi: CapCut "Remove BG", AE Roto Brush, Remotion uchun oldindan `rembg`/RVM bilan alfa-kanal).
- Ostida bir xil so'zning 2px konturli (outline) nusxasi, 40% shaffof, 30% pastroq.
- Fon ixtiyoriy: ingichka grid (60 px katak, 8% oq).
- Kirish: y −40→0, 10 kadr. Ustida T1 pill-teglar.
Ishlatish: "chunki", "lekin", "aslida" kabi burilish so'zlari — videoda 1–2 marta.

## T4 — So'z rang/o'lcham urg'usi
Kulrang (50% oq) kichik so'z → oq katta (scale 0.8→1.15→1, 10 kadr). Salbiy so'zlar ("zarar") uchun.

## T5 — Ijtimoiy tarmoq mockup (to'liq ekran)
- Instagram post/profil: real skrin yoki qayta chizilgan UI. Muhim raqam aksent pill bilan ajratiladi va **almashadi** (39K → 50K, 12 kadr hisoblagich).
- Kirish: scale 1.08→1 + opacity, 8 kadr; ichida sekin push-in 1.0→1.05 butun davomida.
- 2–4 s.

## T6 — Statistika kartasi
- Frosted karta: oq 70% + backdrop blur 30px, radius 32, soya `0 30px 60px rgba(0,0,0,.15)`. Fon: och kulrang + **deraza soyasi (gobo)** diagonal.
- Gauge: yoy 0→62% (20 kadr, easeOut), raqam bir vaqtda hisoblanadi.
- Kirish: 3D rotateY 35°→0 + rotateZ −12°→0, 14 kadr (v4).
- Chiziqli grafik: chiziq chapdan chiziladi (strokeDashoffset), oxirida nuqta + qiymat pill.

## T7 — Chat-kartochka
Oq karta (telefon xabar oynasiga o'xshash), yuqorida avatar + "mijoz", xabarlar aksent pufakchalarda 6 kadr oraliqda pastdan chiqadi. Fon: oq→aksent gradient. Kursor (qo'l) skroll qiladi.

## T8 — 3D qo'shtirnoq iqtibos
Gigant aksent qo'shtirnoq (”) 3D ekstruziya, aylanib kiradi (rotateY 90→0, 16 kadr), ichida oq karta iqtibos matni bilan, yozuv mashinkasi effekti.

## T9 — Grid-sahna (bog'langan kartalar)
Oq fon + 60 px katak chiziqlari, burchakda aksent glow. 3–5 karta (aksent pill + oq pastki pill), orasida uzuq-uzuq egri chiziq. Virtual kamera kartadan kartaga panoramalanadi (har biriga ~1 s). Ro'yxat/sabablarni sanaganda.

## T10 — Qo'lda chizilgan aylana + kursor
Aksent (yoki to'q sariq) qo'l chizig'i 4px, matn atrofida 12 kadrda chiziladi; so'ng qo'l-kursor kirib "bosadi" (scale 1→0.9→1) + click SFX.

## T11 — Ism titri
Tor condensed UPPERCASE, 110–140 px, oq. Harflar alohida: har biri tasodifiy y (−80…+80) va kechikish (0–8 kadr) bilan joyiga tushadi (v5 "MEN BIRGA", "ALIMA OYBEKOVNA"). Shu payt chap-yuqorida odamning cutout fotosi (30–40% kenglik) scale-pop bilan.

## T12 — PiP B-roll
Chap-yuqori burchak, kenglik 34–40%, radius 18–24, ingichka soya. Gapiruvchi to'liq kadrda qoladi. Har gap/fikrga mos B-roll almashadi (cut). Subtitr bu holatda o'ng-yuqoriga ko'chadi (1–2 so'z, condensed UPPERCASE 70–90 px).

## T13 — Emotsional uslub almashinuvi
Yaqin plan (yoki 1.6× crop) + fon blur, subtitr pastki 22–28% da, **kursiv serif lowercase** 56–64 px, oq, so'zma-so'z fade. Grafika yo'q. Musiqa yumshoq/pianino. Xulosa yoki shaxsiy e'tirof uchun — videoda bir marta.

## T14 — B-roll + shisha karta
To'liq ekran B-roll (tabiat, shahar, ofis) + markazda glassmorphism karta (oq 18%, blur 24px, 1px oq 40% chegarasi). Ichida kalendar/ikonka/ro'yxat animatsiyasi.

## T15 — Oldin/keyin wipe (VFX, virtual studiya)
Vertikal wipe chapdan o'ngga, 10–12 kadr, chegara 20–40px yumshoq. Keyin 0.3 s ichida zoom-out (1.15→1.0) yangi sahnani ochadi. Har 3 s da qayta oldin ↔ keyin.

## T16 — Progress HUD 0→100%
"Oldin" kadri desaturatsiya 60% + yorug'lik −25%. Ko'krak balandligida aylana loader + foiz (qizil → sariq → yashil), ostida progress chiziq. 2–2.5 s, 100% da keskin cut "keyin"ga. Subtitr aksenti = HUD yashili.

## T17 — Obuna stikeri / CTA
Oq pill karta: dumaloq avatar 64 px + @username + aksent/ko'k "Obuna" tugmasi. Scale-pop, 1 s dan keyin kursor bosadi → tugma "Obunasiz" kulrangga o'tadi + click SFX. Yoki T1 formatida savol + "izohlarda yozib qoldiring".

## T18 — Logo sting (365 Full Service)
Qora fon (#0B0A0F), aksent qizil. Ikki nuqta → bitta → radar halqalari (3–4 ta, kengayib so'nadi) → bo'laklangan/glitch "365" yig'iladi → nishon belgisi → "FULL SERVICE / ADVERTISING AGENCY". 4–6 s, riser + hit SFX. Faqat agentlik portfolio/reklama oxirida.

## T19 — Punch-in / jump-cut
- Oddiy: gaplar orasidagi pauzani kes, har ikkinchi kesimda 1.15–1.25× crop (yuz markazda).
- Urg'u: 1.6–2× close-up (v3 2 s, 45 s).
- Tranzitsiya: 4–6 kadr gaussian blur (0→30→0) bilan B-roll ga o'tish (v3 42.5 s).

---

## ffmpeg retseptlari

```bash
# Loudness −14 LUFS, −1 dBTP (namunalar standarti)
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1:LRA=7 -c:v copy -c:a aac -b:a 192k -ar 48000 out.mp4

# 9:16 1080x1920 ga keltirish (ortiqchasini qirqish)
ffmpeg -i in.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" -c:v libx264 -crf 18 -preset slow -c:a copy out.mp4

# Punch-in 1.2× (statik), yuz yuqori 40% da bo'lsa y ni moslang
ffmpeg -i in.mp4 -vf "crop=iw/1.2:ih/1.2:(iw-iw/1.2)/2:(ih-ih/1.2)*0.4,scale=1080:1920" out.mp4

# Oldin/keyin wipe (T15): 2 klip, 0.4 s wipeleft
ffmpeg -i before.mp4 -i after.mp4 -filter_complex "[0:v][1:v]xfade=transition=wipeleft:duration=0.4:offset=2.0,format=yuv420p" -an out.mp4

# "Oldin" kadrini desaturatsiya + qorong'ilash (T16)
ffmpeg -i in.mp4 -vf "eq=saturation=0.4:brightness=-0.08" out.mp4

# Blur tranzitsiya (T19) xfade bilan
ffmpeg -i a.mp4 -i b.mp4 -filter_complex "[0:v][1:v]xfade=transition=hblur:duration=0.2:offset=3.0" out.mp4

# ASS subtitrni kuydirish (so'zma-so'z animatsiya ASS \t teglar bilan)
ffmpeg -i in.mp4 -vf "ass=subs.ass" -c:a copy out.mp4

# Yakuniy eksport
ffmpeg -i in.mp4 -c:v libx264 -profile:v high -pix_fmt yuv420p -b:v 14M -maxrate 16M -bufsize 28M -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart final.mp4
```

## Remotion komponent g'oyalari
Har texnika = bitta komponent, props: `text`, `accent`, `startFrame`, `durationInFrames`.
- `<KeywordBlock pill="qancha pul" word="MANGA" sub="taklif qilishsa" variant="v3|v4" />`
- `<SectionMarker n={1} label="mijoz turi" variant="bar|square" />`
- `<StatCard type="gauge|counter|line" value={62} labels={[...]} />`
- `<NameTitle name="ALIMA OYBEKOVNA" photo="..." />`
- `<PipBroll src="..." />`, `<FollowSticker avatar="..." username="halida_me" />`
- `<WordCaptions words={[{text,start,end,emphasis}]} style="condensed|serif-italic|grotesk" />`
Transkript → `words[]` (Whisper word timestamps) → har so'z uchun `emphasis` ni 4-bo'lim qoidalariga ko'ra belgila.
Remotion qurilishi uchun `remotion:remotion-best-practices`, `remotion:remotion-captions` skillarini yukla.
