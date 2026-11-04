---
name: montaj-uslubi
description: Alistar montaj uslubi — vertikal (9:16) Reels/Shorts/TikTok "talking head" videolarini montaj qilish qoidalari. Foydalanuvchi yuklagan 5 ta namuna videodan o'rganilgan texnikalar (kinetik tipografiya, pill-teglar, UI-kartochkalar, green screen → virtual studiya, B-roll PiP, logo sting) va ularni vaziyatga qarab tanlash qoidalari. Har qanday video edit, montaj, reels, subtitr, motion-grafika, B-roll, tranzitsiya, CapCut/Premiere/After Effects/Remotion/ffmpeg ish so'ralganda ishlat. Yangi namuna video berilsa — scripts/analyze_reference.sh bilan o'rganib, shu skillni boyit.
---

# Alistar montaj uslubi (9:16 talking-head)

Bu skill 8 ta namuna videodan o'rganilgan. Batafsil tahlil: `references/video-tahlillari.md`.
Har bir texnikaning parametrlari va qurish retsepti: `references/texnikalar.md`.
Kadrlardan vizual namuna: `references/kadrlar/*.jpg` (har doim kerakli uslubning rasmini ochib ko'r).

## 1. Ish tartibi (har bir editda)

1. **Materialni o'rgan**: davomiylik, kadr o'lchami, yoritilish, kiyim ranglari, gapiruvchi soni, green screen bormi.
   `bash .claude/skills/montaj-uslubi/scripts/analyze_reference.sh <video>` — kesimlar, kontakt-varaq, LUFS.
2. **Matnni (transkript) bo'laklarga ajrat**: har gapdan 1 ta *kalit so'z* tanla — u katta bo'ladi, qolgani kichik.
3. **Uslubni tanla** (2-bo'lim jadvali) va **palitrani** kiyim/fon rangidan ol.
4. **Ritm kartasini tuz** (3-bo'lim): har 2–4 soniyada bitta vizual o'zgarish.
5. **Texnikalarni vaziyatga qarab qo'y** (4-bo'lim qoidalari).
6. **Ovoz**: −14 LUFS integrated (barcha namunalar aynan −14.1…−14.3), SFX ni grafikaga sinxronla.
7. **QA** (6-bo'lim) dan o'tkaz, keyin eksport: 1080×1920 (namunalar 720×1280 edi — biz yaxshiroq qilamiz), 30fps, H.264.

## 2. Uslubni tanlash

| Vaziyat / kontent | Uslub | Namuna |
|---|---|---|
| Ekspert maslahati, "3 xil mijoz", ro'yxat, ta'limiy | **A. Sariq kinetik** — katta UPPERCASE kalit so'z + sariq pill-teg + oq grid-UI sahnalar | v3 |
| Shaxsiy brend, premium, ayol auditoriya, statistika | **B. Bordo minimal** — lowercase qalin grotesk + rangli pill + muzli (frosted) UI kartalar | v4 |
| Podkast, intervyu, hikoya, "kimlar bilan ishladim" | **C. Podkast + B-roll** — tor (condensed) UPPERCASE 1–2 so'zli subtitr + burchakda PiP B-roll | v5 |
| Klinika/xizmat reklamasi, arab/xalqaro mijoz, "oldin-keyin" | **D. Virtual studiya** — green screen → 3D sahna, neon matn, progress HUD | v1, v2 |
| Agentlik portfolio / showreel oxiri | **E. Logo sting** — 365 Full Service logo animatsiyasi (2–6 s) | v1 oxiri |
| Biznes/tadbirkorlik g'oyasi, qisqa (8–20 s), xalqaro/premium | **F. Glass 3D kinematik** — monoxrom fon, odam ortida shisha panel, 3D metafora-ikonka cutawaylar, har sahna o'z rangida, ~1 s ritm | v6 |
| Shaxsiy brend, "nega sotolmaysan", ekspert reels, qora/qorong'i fon | **G. Sariq-qora kinetik** — matn bosh tepasida, aksent = mebel/kiyim rangi, doimiy kanal belgisi, hisoblagich, portfolio devori | v7 |
| Agentlik/xizmat taqdimoti, studiya, iliq muhit | **H. Studiya + shisha arka** — oltin glow matn, shisha arka, oldingi plan blur kartalar, 2 kamera, BTS kadr, oq end-card logo | v8 |

Uslublarni aralashtirish mumkin, lekin **bitta videoda bitta asosiy shrift oilasi va bitta aksent rang** bo'lsin.
Palitra qoidasi: aksent rang = gapiruvchi kiyimining rangi yoki uning komplementi (v3: qizil kostyum → sariq aksent; v4: bordo kostyum → bordo aksent; v5: oq/jigarrang → oq matn, sariq faqat 1–2 joyda; v7: sariq stul → sariq matn; v8: qizil studiya + lampa → oltin matn, qizil aksent; v6: ko'k fon → ko'k panel, cutawaylar o'z rangida).

## 3. Ritm (namunalardan o'lchangan)

- **Hook ≤ 1.5 s**: birinchi kadrda allaqachon animatsion katta matn bo'lsin (v5: "MEN BIRGA" harflar sochilib yig'iladi; v3: "MAN" keng trekingdan yig'iladi). Sukut yoki bo'sh kadr bilan boshlama.
- **Vizual o'zgarish har 2–4 s** (v3: 23 ta kesim / 57 s ≈ 2.5 s; v4: 18 / 48 s ≈ 2.7 s; F uslubi (v6) — har ~1 s, faqat qisqa videoda). O'zgarish = kesim, punch-in, to'liq ekranli grafika yoki yangi matn bloki.
- **Matn so'z-so'z** chiqadi, gapiruvchining ovoziga ±2 kadr aniqlikda.
- **To'liq ekranli grafika (cutaway)**: 2–5 s, har 10–15 s da bittadan, gapiruvchi ovozi davom etadi.
- **Kuchli punch-in** (wide → close, ~1.6–2×) faqat urg'uli gapda; oddiy jump-cut da 1.15–1.25×.
- **Final 3–5 s**: CTA ("izohlarda yozib qoldiring", "obuna bo'ling" tugmasi + kursor klik) yoki logo sting.

## 4. Vaziyat → texnika qoidalari

| Gapda nima bor | Nima qilinadi (texnika nomi `references/texnikalar.md` da) |
|---|---|
| Asosiy fikr / kalit so'z | **T1 Kalit so'z bloki**: katta so'z + tepada kichik pill-teg + pastda kichik izoh qatori |
| Tartib raqami ("birinchi", "#2 mijoz turi") | **T2 Bo'lim belgisi**: "#1 mijoz turi" (chap aksent chiziq) yoki chap-yuqorida rangli kvadratda "1" |
| Sanab o'tish ("1, 2, 3") | **T2b Raqam plitkalari** "1 2 3" ketma-ket pop |
| Raqam, foiz, statistika | **T6 Statistika kartasi**: gauge "%62", hisoblagich "92.000", chiziqli grafik — frosted yoki oq kartada |
| Instagram, obunachi, post haqida | **T5 Ijtimoiy tarmoq mockup**: profil skrini (raqamni pill bilan ajrat, 39K→50K), post kartasi, chat kartasi |
| Mijoz gapi, dialog, iqtibos | **T7 Chat-kartochka** yoki **T8 Katta 3D qo'shtirnoq** ichida karta |
| Bir nechta salbiy misol / sabablar | **T9 Grid-sahna**: oq katak fonda uzuq-uzuq chiziq bilan bog'langan kartalar, kamera kezadi |
| Eng muhim ibora | **T10 Qo'lda chizilgan aylana + kursor klik** |
| "Chunki", "lekin" kabi burilish so'zi | **T3 Odam ortidagi gigant matn** (konturli exo bilan) |
| Ism, brend, mashhur odam | **T11 Ism titri** (harfma-harf sochilib yig'iladi) + chap-yuqorida foto/kesik (cutout) |
| Gapda aytilgan loyiha/voqea | **T12 PiP B-roll**: chap-yuqori burchakda yumaloq burchakli telefon-yozuv |
| Emotsional xulosa | **T13 Uslub almashinuvi**: yaqin kamera + pastda kursiv serif lowercase subtitr, musiqa yumshaydi |
| Joy/muhit haqida, "har kuni" | **T14 B-roll + shisha kartochka** (masalan, kalendar "HAR KUNI stabil kontent") |
| Before/after, VFX ko'rsatish | **T15 Wipe-oldin/keyin**, **T16 Progress HUD 0→100%** |
| Shaxsiy brend / CTA | **T17 Obuna stikeri**: avatar + @username + "obuna" tugma pop, kursor bosadi |
| Video oxiri (agentlik) | **T18 Logo sting** (qorong'i brend) yoki **T35 Ko'krak oldi logo + oq end-card** (yorug' brend) |
| Video boshidagi asosiy da'vo | **T20 Odam ortidagi shisha panel** |
| Ijobiy/salbiy burilish ("foyda tushyapti") | **T21 3D ikonka-metafora cutaway** |
| Murakkablik, "ko'p ish/ko'p muammo" | **T22 3D ob'ekt + orbita kartalar** |
| Cutaway dan gapiruvchiga qaytish | **T23 Focus-pull** |
| Ikki qismli ibora ("ko'proq *xarajat*") | **T24 Aralash vaznli so'z jufti** (+ emoji pufakcha) |
| Seriya/kanal kontenti | **T25 Doimiy kanal belgisi** |
| Qisqa urg'uli ibora ("chunki oddiy…") | **T26 Rangli karta + egilgan matn + bo'linish** |
| Layk, mashhurlik, natija o'sishi | **T27 Layk hisoblagich kartasi** |
| "Biz ko'p loyiha qildik", ishonch | **T28 Portfolio devori** (Alistar ishlaridan) |
| Dizayn/yaratish jarayoni, "pul yonyapti" | **T29 Tanlov ramkasi / yonayotgan qog'oz** |
| Eng kuchli 1 so'z | **T30 Chaqmoq-flourish / cho'ziluvchi so'z** |
| Xizmatlar ro'yxati | **T31 Shisha arka + yon vertikal matn**, **T32 Oltin glow sarlavha** |
| Chuqurlik, premium his | **T33 Oldingi plan blur kartalar** |
| Ikki kamera bo'lsa / agentlik reklamasi | **T34 Ikki kamera + BTS kadr** |

Cheklovlar: bir vaqtda ekranda ≤ 3 ta matn qatlami; yuz hech qachon matn bilan yopilmaydi (matn ko'krak/bel balandligida, bosh tepasida yoki odam ortida); bitta texnika ketma-ket 3 martadan ortiq takrorlanmasin — almashtir.

## 5. Takomillashtirish (namunalardan ham yaxshiroq qilish)

Namunalarda kuzatilgan zaif joylar va biz qiladigan yaxshilanishlar:
1. **Sifat**: namunalar 720p — biz 1080×1920, bitreyt ≥ 12 Mbps.
2. **Xavfsiz zona**: pastki 18% (IG caption/tugmalar) va o'ng 12% ga muhim matn qo'yma. v5 dagi o'ng tomon subtitri IG tugmalariga yaqin — chaproqqa sur.
3. **SFX sinxroni**: pill pop → "pop/tick", karta kirishi → "whoosh" (−18 dB), kursor → "click", raqam hisoblagich → "tick" seriyasi, logo → "riser + hit". Har biri grafika kadrida.
4. **Musiqa**: nutq ostida −22…−26 dB, nutq to'xtaganda ducking ochiladi; emotsional qismda musiqa almashadi.
5. **Kontrast**: oq matn yorug' fonda — 20–30% qora soya/blur. Pill-teg matnining kontrasti ≥ 4.5:1.
6. **Rang**: teri tonini tabiiy qoldir, fonni biroz sovuqroq/qorong'iroq qil (subyekt ajralib chiqadi); hamma kadrlar bir xil grade.
7. **Loop**: oxirgi kadr birinchi kadrga mos bo'lsa qayta ko'rish ortadi.
8. **Subtitr to'liqligi**: v3/v4 da faqat kalit so'zlar bor — ovozsiz ko'ruvchi uchun ixtiyoriy to'liq subtitr qatlami (kichik, past).
9. **Har yangi edit tugagach**: nima ishladi/nima ishlamadi — `references/video-tahlillari.md` oxiridagi "O'rganilganlar jurnali"ga 1–2 qator yoz.

## 6. QA ro'yxati (eksportdan oldin)

- [ ] Birinchi 1.5 s da harakatlanuvchi katta matn/hook bor
- [ ] 4 s dan uzun statik joy yo'q
- [ ] Matn ovoz bilan sinxron (±2 kadr), imlo (o', g', sh) to'g'ri — `o'` uchun to'g'ri apostrof `oʻ`/`o'` bir xil ishlatilgan
- [ ] Yuz yopilmagan, xavfsiz zonalar buzilmagan
- [ ] Bitta shrift oilasi, bitta aksent rang
- [ ] −14 LUFS, peak ≤ −1 dBTP, kliping yo'q
- [ ] CTA yoki logo bilan tugaydi
- [ ] 1080×1920, 30fps, H.264, AAC 48 kHz

## 7. Asboblar

- **Remotion** (kod bilan, takrorlanuvchi shablonlar): `remotion:*` skillari. Har texnika uchun komponent g'oyasi `references/texnikalar.md` da.
- **ffmpeg** (tez avtomatik ishlar: kesish, punch-in, loudnorm, subtitr kuydirish): retseptlar `references/texnikalar.md` oxirida.
- **CapCut / After Effects** — qo'lda montaj qiluvchi uchun parametrlar (davomiylik, easing, o'lcham) o'sha faylda.
