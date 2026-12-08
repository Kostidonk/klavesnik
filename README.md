# Klávesník

Píše za vás text v libovolném okně, vámi nastavenou rychlostí a s úmyslnými překlepy.

- Píše do libovolného okna, které je právě aktivní, s odpočtem, abyste do něj mohli nejprve kliknout.
- Rychlost lze nastavit buď jako celkovou dobu psaní (v sekundách), nebo jako rychlost (znaky za minutu).
- Lze nastavit počet překlepů, které zůstávají v textu (nic se neopravuje).
- Režim „Přirozené psaní“: nepravidelný rytmus, pauzy po interpunkci, pomalejší psaní diakritiky a velkých písmen a tři druhy překlepů (sousední klávesa, prohozená písmena, zdvojené písmeno). Pokud je vypnutý, vytvářejí se pouze překlepy způsobené sousedními klávesami a rytmus psaní je rovnoměrný.
- Načtení textu z obrazovky: přetažením obdélníku přes libovolný text jej OCR rozpozná a vloží do textového pole.
- Stisknutím klávesy ESC lze kdykoli psaní zastavit.

Vyžaduje Python 3.9 až 3.13. Novější verze (3.14 a vyšší) nejsou podporovány.

```
pip install pynput mss pillow numpy rapidocr onnxruntime customtkinter
```

OCR je volitelné. Bez knihoven rapidocr a onnxruntime aplikace stále funguje a pouze tlačítko OCR zobrazí chybu.

```
python Klavesnik.py
```

1. Vložte text do pole, nebo klikněte na Načíst z obrazovky (OCR) a vyberte oblast.
2. Zvolte rychlost: Doba psaní (sekundy) nebo Rychlost (znaky za minutu).
3. Nastavte Počet chyb (počet překlepů) a Odpočet před startem (sekundy odpočtu).
4. Klikněte na Start a před koncem odpočtu klikněte do cílového okna.

**Možnosti:**

- Spojit zalomené řádky: spojuje pevně zalomené řádky z OCR do souvislého textu.
- Připojit k existujícímu textu: připojí výstup OCR k již existujícímu textu namísto nahrazení obsahu pole.
- Přirozené psaní: režim přirozeného psaní (viz výše).

| Soubor       | Účel                                                                                |
| ------------ | ----------------------------------------------------------------------------------- |
| Klavesnik.py | Grafické uživatelské rozhraní (customtkinter), výběr oblasti obrazovky              |
| psani.py     | Modul pro psaní: plánování překlepů, časování, stisky kláves, sledování klávesy ESC |
| ocr.py       | Modul OCR používaný grafickým rozhraním (load() a read_text())                      |

- Vyvinuto pro Windows (písmo Segoe UI, podpora DPI). Na ostatních platformách může fungovat, ale nebylo to ověřeno.
- V systému macOS udělte terminálu nebo aplikaci oprávnění pro přístupnost (Accessibility), jinak knihovna pynput nebude moci psát ani zachytávat klávesu ESC.
- Překlepy zůstávají ve výsledném textu, takže napsaný text se bude lišit od původního o vámi nastavený počet překlepů.
- Snímání obrazovky využívá pouze primární monitor.
