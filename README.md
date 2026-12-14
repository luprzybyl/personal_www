# przybyl.it — strona z ofertą

Statyczna, dwujęzyczna (PL/EN) one-pager z ofertą Łukasza Przybyła: diagnoza AI w firmie, pilot/wdrożenie oraz szkolenie dla zespołów. Czysty HTML + CSS, bez build stepu i bez zależności.

## Struktura

| Ścieżka | Rola |
|---|---|
| `index.html` | Wersja polska (`/`), `lang="pl"` |
| `en/index.html` | Wersja angielska (`/en/`), `lang="en"` |
| `css/style-hybrid.css` | **Jedyny aktywny arkusz** — używany przez obie wersje |
| `css/style-{terminal,professional,professional2,birthday}.css` | Stare warianty wizualne (nieużywane przez żywe strony) |
| `js/style-switch.js` | Przełącznik stylów ze starej wersji; żadna strona go już nie ładuje |
| `explorations/index.html` | Samodzielny podgląd kierunków wizualnych (nie część strony) |
| `preview/`, `img/` | Zrzuty ekranu ze starych motywów i tło; nieużywane przez żywe strony |

## Sekcje strony

Hero → doświadczenie (`#doswiadczenie`) → diagnoza i cennik (`#diagnoza` / `#diagnosis`) → ścieżka (diagnoza, pilot, produkcja) → szkolenie (`#szkolenie` / `#training`) → zasady → stopka z kontaktem (`#kontakt` / `#contact`).

## Uruchomienie lokalnie

```sh
python -m http.server 8000
# http://localhost:8000/      (PL)
# http://localhost:8000/en/   (EN)
```

Serwuj z korzenia repo — przełącznik języka używa ścieżek bezwzględnych (`/`, `/en/`), więc `file://` nie zadziała poprawnie.

## Wdrożenie

Wystarczy hosting plików statycznych na domenie `przybyl.it` (kanoniczne URL-e i `hreflang` są na to ustawione). Nie ma build stepu. Skrypt `./deploy.sh` kopiuje stronę przez rsync do `mydevil:domains/przybyl.it/public_html/` (nadpisuje pliki, niczego nie kasuje; pomija `.git`, `.venv`, `preview/`, `explorations/` i pliki dokumentacji). Podgląd bez zmian: `./deploy.sh -n`.

## Konwencje

- Treść PL i EN prowadzimy równolegle — zmiana w jednym pliku zwykle wymaga zmiany w drugim (ceny, zakres, kontakt).
- Cały wygląd w `css/style-hybrid.css`, bez inline CSS. Jedyny JS to skrypt analityczny (`script.js` z wykr.es, `data-website-id`) w `<head>` obu stron.
- Google Tag Manager (`GTM-WR7GX6V3`) jest w `<head>` obu stron jako skrypt zależny od zgody (`data-consent="analytics"`); ładuje się dopiero po akceptacji banera. Tagi GA4 konfiguruje się w panelu GTM.
