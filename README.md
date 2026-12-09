# Klávesník

Malá desktopová aplikace, která za vás píše text zvolenou rychlostí a s vámi nastavenými překlepy. Vložte text nebo jej zachyťte z obrazovky pomocí OCR, stiskněte **Start**, klikněte do cílového okna a aplikace text postupně vypíše. Uživatelské rozhraní je v češtině a model překlepů předpokládá české rozložení klávesnice QWERTZ.

## Funkce

- **Ovládání rychlosti**: nastavte celkovou dobu psaní v sekundách nebo rychlost v počtu znaků za minutu.
- **Přirozený režim**: nepravidelný rytmus, pauzy po interpunkci a zalomení řádků, pomalejší psaní znaků s diakritikou a velkých písmen a tři druhy překlepů (sousední klávesa, prohozená písmena, zdvojené písmeno). Vypnutím této funkce dosáhnete rovnoměrného rytmu psaní.
- **Počet překlepů**: zvolte, kolik chyb má být vloženo. Překlepy se napíší a zůstanou v textu, nebudou automaticky opraveny.
- **OCR ze obrazovky**: přetažením obdélníku označte libovolný text; rozpoznávání probíhá offline pomocí nástroje [Tesseract](https://github.com/tesseract-ocr/tesseract) s českými jazykovými daty. Volitelně lze spojovat zalomené řádky a odstraňovat dělení slov.
- **ESC** kdykoli zastaví psaní, a to i uprostřed pauzy.

## Instalace

Python 3.10 nebo novější (logika byla testována na verzi 3.12; nejsou potřeba žádné předkompilované ML balíčky) s knihovnou tkinter (součást instalátorů z python.org; na Debianu/Ubuntu: `sudo apt install python3-tk`).

```bash
git clone https://github.com/Kostidonk/klavesnik.git
cd klavesnik
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python Klavesnik.py
```

### Tesseract (vyžadován pouze pro OCR)

OCR využívá program Tesseract, takže není potřeba žádná závislost na ONNX/PyTorch a aplikace funguje s jakoukoli verzí Pythonu, pro kterou jsou dostupné balíčky Pillow. Psaní funguje i bez něj.

- **Windows**: nainstalujte [verzi od UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki) a v části s dodatečnými jazykovými daty zaškrtněte **Czech**. Výchozí cesta `C:\Program Files\Tesseract-OCR` se rozpozná automaticky.
- **macOS**: `brew install tesseract tesseract-lang`
- **Linux**: `sudo apt install tesseract-ocr tesseract-ocr-ces`

Správnost instalace ověřte příkazem `tesseract --list-langs`; v seznamu musí být uvedeno `ces`.

## Poznámky

- **macOS**: udělte terminálu/Pythonu oprávnění *Accessibility* (Zpřístupnění) a *Screen Recording* (Záznam obrazovky), jinak nebude fungovat psaní ani zachytávání OCR.
- **Linux**: `pynput` vyžaduje X11. Wayland není podporován.
- OCR zachycuje pouze **primární monitor**.
- Psaní do jiných aplikací může být v rozporu s pravidly některých webových stránek, zkoušek a her. Používejte aplikaci zodpovědně.

## Soubory

| Soubor | Účel |
|---|---|
| `Klavesnik.py` | Grafické uživatelské rozhraní a výběr oblasti obrazovky |
| `psani.py` | Plán psaní, generování překlepů a časování |
| `ocr.py` | Rozhraní pro Tesseract a rekonstrukce textu |