# **Klávesník**

Malá desktopová aplikace, která za vás píše text tempem a s překlepy, které si zvolíte. Vložte text nebo jej zachyťte z obrazovky pomocí OCR, stiskněte **Start**, klikněte do cílového okna a aplikace text postupně vypíše. Uživatelské rozhraní je v češtině a model překlepů předpokládá české rozložení klávesnice QWERTZ.

## **Funkce**

- **Ovládání rychlosti:** Nastavte celkovou dobu psaní (v sekundách) nebo rychlost (počet znaků za minutu).
- **Přirozený režim:** Nerovnoměrný rytmus, pauzy po interpunkci a zalomení řádků, pomalejší psaní znaků s diakritikou a velkých písmen a tři druhy překlepů (sousední klávesa, prohozená písmena, zdvojené písmeno). Pro rovnoměrný rytmus lze tuto funkci vypnout.
- **Počet překlepů:** Zvolte, kolik chyb bude vloženo. Překlepy se napíší a zůstanou v textu, nebudou opraveny.
- **OCR ze obrazovky:** Tažením myši vyberte obdélníkovou oblast s libovolným textem; rozpoznávání probíhá offline pomocí [RapidOCR](https://github.com/RapidAI/RapidOCR?utm_source=chatgpt.com) s českým modelem. Volitelně lze spojovat zalomené řádky a odstraňovat dělení slov spojovníkem.
- **ESC:** Kdykoli zastaví psaní, a to i uprostřed pauzy.

## **Instalace**

Python verze 3.10 nebo novější s knihovnou tkinter (je součástí instalačních balíčků z python.org; na Debianu/Ubuntu: `sudo apt install python3-tk`).

```
git clone https://github.com/Kostidonk/klavesnik.git
cd klavesnik
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python Klavesnik.py
```

Modely OCR se po spuštění načítají na pozadí; psaní funguje okamžitě.

## **Poznámky**

- **macOS:** Udělte svému terminálu/Pythonu oprávnění *Zpřístupnění* a *Nahrávání obrazovky*, jinak nebude fungovat psaní ani snímání obrazovky pro OCR.
- **Linux:** `pynput` vyžaduje X11. Wayland není podporován.
- OCR snímá pouze **primární monitor**.
- Psaní do jiných aplikací může být v rozporu s pravidly některých webových stránek, zkoušek a her. Používejte aplikaci zodpovědně.

## **Soubory**

| Soubor         | Účel                                                    |
| -------------- | ------------------------------------------------------- |
| `Klavesnik.py` | Grafické uživatelské rozhraní a výběr oblasti obrazovky |
| `psani.py`     | Plán psaní, generování překlepů a časování              |
| `ocr.py`       | Rozhraní pro RapidOCR a rekonstrukce textu              |