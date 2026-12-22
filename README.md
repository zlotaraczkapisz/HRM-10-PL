# HRM-10 Po Polsku

Polskie menu i 7 nowych trybów pomiaru dla miernika FNIRSI HRM-10 z oprogramowaniem **V0.4**.

*English summary below.*

![Zmiany w wersji PL9](docs/zmiany.png)

> **Nieoficjalna przeróbka.** Projekt nie jest związany z firmą FNIRSI. Wgrywasz na własne ryzyko, a przeróbka może unieważnić gwarancję.

## Co dochodzi

| Tryb | Co pokazuje |
|---|---|
| Zwarcie | pika tym szybciej, im mniejsza rezystancja, i pamięta najniższy wynik |
| Porównaj | różnica w % względem wzoru, np. dobrego MOSFET-a |
| Ogniwo | napięcie, opór i ocena: dobre / średnie / zużyte |
| Pary | numer najbardziej podobnego ogniwa, do 60 sztuk |
| Kondensator | pojemność i ESR z oceną, sygnał 1 kHz, od ok. 0,2 µF |
| Cewka | indukcyjność i rezystancja |
| Kondensator 125 Hz | **próbny**, do elektrolitów, od ok. 1,5 µF |

Poza tym:

- całe menu po polsku (zamiast chińskiego), angielski zostaje,
- automatyczny zapis wyników do `pomiary.csv` po ustabilizowaniu,
- wynik w kolorze zielonym, pomarańczowym lub czerwonym,
- REL, czyli odejmowanie rezystancji przewodów,
- gotowe progi M1–M8 dla typowych ogniw i akumulatora AGM 12 V,
- rezystancja w historii i progi z 5 miejscami po przecinku.

## Instalacja

1. Sprawdź wersję w mierniku: `System settings` → `Factory default`. Musi być **V0.4**. Przy innej wersji nie wgrywaj.
2. Przygotuj oryginalny plik V0.4. Nie ma go w tym repozytorium, bo należy do FNIRSI. Potrzebny jest dokładnie ten:

   ```
   nazwa:    HRM-10_V0.4_app_flashable.bin
   rozmiar:  255 556 bajtów
   SHA-256:  1f4626477f69fc822602971de306bcff3f52b122296ef78bd1e8e9725885935c
   ```

3. Pobierz i otwórz w przeglądarce plik `index.html`, wybierz oryginał i pobierz `HRM-10_V0.4_PL9.bin`. Możesz też użyć Pythona:

   ```
   python3 nakladka/naloz.py HRM-10_V0.4_app_flashable.bin
   ```

   Oba sposoby sprawdzają plik przed zmianą i po niej.

4. Naładuj miernik i podłącz go do komputera przez USB.
5. Włącz go, trzymając **lewy przycisk**. Pojawi się dysk `HRM-10 IAP`.
6. Skopiuj na niego plik PL9 z dysku komputera, nie z sieci ani chmury.
7. Wybierz `Settings` → `Language` → `Polski`.

**Powrót:** wgraj tak samo oryginalny plik V0.4. Nakładka nie zmienia bootloadera ani danych kalibracji.

## Obsługa

Na ekranie głównym **przytrzymaj**:

| Przycisk | Działanie |
|---|---|
| Góra | następny tryb |
| Dół | akcja trybu: kasuj minimum, zapisz wzór, zmień grupę lub zacznij od nowa |
| Lewy | REL włącz / wyłącz |
| Prawy | ustawienia |
| OK | wyłączenie miernika |

## Bezpieczeństwo

- Kondensatory **rozładuj przed pomiarem**. Miernik znosi najwyżej 100 V. Ostrzeżenie „NAŁADOWANY” pojawia się dopiero po przyłożeniu końcówek.
- Badany układ odłącz od zasilania.
- Miernik nie wykrywa upływu ani przebicia pod napięciem roboczym.

## Co jest sprawdzone

Porównanie z testerem elementów, sygnał 1 kHz:

| Kondensator | HRM-10 PL | Tester | Wersja |
|---|---|---|---|
| foliowy 0,47 µF | 458 nF | 450 nF | PL7 |
| elektrolit 680 µF | 615 µF, ESR 49 mΩ | 622 µF, ESR 0,05 Ω | PL6 |
| elektrolit 4,7 µF | 3,91 µF, ESR 9,95 Ω | 4,27 µF, ESR 9,1 Ω | PL6 |
| elektrolit 10 µF | 8,31 µF, ESR 2,58 Ω | 9,68 µF, ESR 1,6 Ω | PL6 |

Od PL9 pojemność i indukcyjność wychodzą o 1,4% większe niż w tabeli: miernik podaje sygnał 986 Hz, a wcześniejsze wersje liczyły jak dla równych 1000 Hz.

Małe elektrolity wychodzą niżej, najpewniej dlatego, że ich pojemność maleje z częstotliwością. Stąd próbny tryb 125 Hz.

**Jeszcze niesprawdzone na prawdziwych częściach:** cewki i tryb 125 Hz. Działają w emulatorze.

## Budowanie ze źródeł

Potrzebne: Linux, Python 3, czcionka [Inter](https://rsms.me/inter/) i oryginalny plik V0.4.

```
pip install -r src/requirements.txt
export HRM10_V04=/sciezka/HRM-10_V0.4_app_flashable.bin
export INTER_DIR=/sciezka/do/Inter
python3 src/buduj.py HRM-10_V0.4_PL9.bin
```

| Plik | Zawartość |
|---|---|
| `src/tlumaczenie.py` | polskie napisy i litery |
| `src/funkcje.py` | kolory, ekran startowy, REL, progi M1–M8 |
| `src/modes.c` | tryby pomiaru i zapis do pliku |
| `src/buduj.py` | składa gotowy plik |

SHA-256 wersji PL9: `917e0bb77f75a34deda722c7887840fb57c31af421961da2eb152c7ee7ee3c3e`

## Podziękowania

Dla nieznanego autora odczytu V0.4 i wersji V0.4b. Stamtąd pochodzi pomysł na 5 miejsc po przecinku i opis pamięci miernika.

## Licencja

Nasz kod: MIT, patrz [LICENSE](LICENSE). Licencja nie obejmuje oryginalnego oprogramowania FNIRSI.

---

## English

Unofficial Polish translation and extra measuring modes for the FNIRSI HRM-10 running firmware **V0.4** only: short finder, compare, cell check, cell matching, capacitance + ESR (1 kHz and experimental 125 Hz) and inductance, with CSV logging. The new modes also have English labels.

The original firmware is not included. Open `index.html`, pick your stock V0.4 file (SHA-256 above) and download the patched one. Then hold LEFT while powering on and copy it to the `HRM-10 IAP` drive. Not affiliated with FNIRSI. Use at your own risk.
