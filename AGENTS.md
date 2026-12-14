# AGENTS.md

Statyczna dwujęzyczna strona ofertowa przybyl.it (HTML + CSS, zero build stepu, jedyny JS to skrypt analityczny w `<head>`). Szczegóły w `README.md`.

## Kluczowe fakty

- Żywe strony: `index.html` (PL) i `en/index.html` (EN). Obie ładują wyłącznie `css/style-hybrid.css`.
- Żywe pliki: `index.html`, `en/index.html`, `css/style-hybrid.css`, `js/site.js`, `img/lukasz.jpg`, `index.txt`, `llms.txt`, `.htaccess`, `robots.txt`, `sitemap.xml`, `deploy.sh`, `tools/`.
- EN nie jest tłumaczeniem słowo w słowo (inny nagłówek hero, inne CTA) — zachowuj ton, nie kalkuj.

## Zasady zmian

- Zmiany treści (ceny, zakres, kontakt, linki) wprowadzaj w obu plikach językowych i sprawdź spójność.
- Zachowaj `hreflang`, przełącznik `.language-switch` (`aria-current="page"` na aktywnym języku) i parę identyfikatorów kotwic (PL: `#dla-firmy`, `#dla-zespolu`, `#kontakt`; EN: `#for-companies`, `#for-teams`, `#contact`).
- Ścieżki: PL używa `css/...`, EN używa `../css/...`; linki między językami są bezwzględne (`/`, `/en/`).
- Zachowaj semantykę i dostępność (landmarki, `aria-label`, `aria-labelledby`, `prefers-reduced-motion`).
- Nie dodawaj frameworków, bundlerów ani zewnętrznych zależności bez wyraźnej prośby. Nie dodawaj komentarzy do kodu, jeśli nie są potrzebne.
- Ton treści: rzeczowy, bez marketingowego nadęcia; zasada „AI tylko gdy ma sens” jest sednem oferty.

## Weryfikacja

```sh
python -m http.server 8000   # sprawdź / oraz /en/ w przeglądarce, desktop i mobile
```

Brak testów i lintera. `.venv` istnieje, ale projekt nie ma kodu Pythona (poza serwerem podglądu).

## index.txt (wersja dla agentów)

- `.htaccess` serwuje `index.txt` zamiast `index.html` klientom z UA typu curl/wget/python lub nagłówkiem `Accept: text/plain` (tylko dla `/`).
- `index.txt` jest po angielsku i musi śledzić ofertę z `index.html` — zmiana cen/zakresu na stronie = aktualizacja `index.txt` (cztery pliki: PL, EN, TXT, llms.txt).

## Serwer (produkcja)

- `przybyl.it` serwuje różne treści wg User-Agenta (`vary: User-Agent`): curl i klienty tekstowe dostają ASCII-owy easter egg w stylu terminala, przeglądarki — właściwą stronę. Przy weryfikacji produkcji używaj nagłówka `-A "Mozilla/5.0 ..."`, nie gołego `curl`.

## Weryfikacja produkcji

Po deployu: `python3 tools/check_site.py` — sprawdza strony, tagi analityki/SEO, kotwice, 404 i routing tekstowy (curl vs przegladarka).

CSP w `.htaccess`: kazde nowe zewnetrzne narzedzie (skrypt, iframe, API) wymaga dopisania do `script-src`/`connect-src`.
