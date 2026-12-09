# Klávesník

Malá desktopová aplikace pro Windows, která za vás píše text rychlostí a s chybami, které si zvolíte. Vložte text nebo jej zachyťte z obrazovky pomocí OCR, stiskněte **Start**, klikněte do cílového okna a aplikace text postupně vypíše. Uživatelské rozhraní je v češtině a model překlepů předpokládá české rozložení klávesnice QWERTZ.

## Funkce

- **Ovládání rychlosti**: nastavte celkovou dobu psaní (v sekundách) nebo rychlost (počet znaků za minutu).
- **Přirozený režim**: nepravidelný rytmus, pauzy po interpunkci a zalomení řádků, pomalejší psaní znaků s diakritikou a velkých písmen a tři druhy překlepů (sousední klávesa, prohozená písmena, zdvojené písmeno). Vypnutím této funkce dosáhnete rovnoměrného rytmu.
- **Počet překlepů**: zvolte, kolik chyb má být vloženo. Překlepy se napíší a zůstanou v textu, neopravují se.
- **OCR ze obrazovky**: přetažením obdélníku označte libovolný text; rozpoznávání probíhá offline pomocí nástroje [Tesseract](https://github.com/tesseract-ocr/tesseract) s českými jazykovými daty. Volitelně lze spojovat zalomené řádky a odstraňovat dělení slov.
- **ESC** kdykoliv zastaví psaní, a to i uprostřed pauzy.

## Instalace (Windows 10/11)

Všechny níže uvedené příkazy jsou určeny pro **PowerShell** (klikněte pravým tlačítkem na Start → *Terminál* nebo *Windows PowerShell*). Nejsou potřeba práva správce.

### 1. Python

Nainstalujte Python 3.10 nebo novější ze stránky [python.org](https://www.python.org/downloads/windows/). V instalačním programu zaškrtněte **Add python.exe to PATH** a ponechte výchozí možnosti (zahrnují také tkinter, který grafické rozhraní potřebuje).

Ověřte, že instalace funguje:

```powershell
py --version
```

### 2. Získání zdrojového kódu

```powershell
git clone https://github.com/Kostidonk/klavesnik.git
cd klavesnik
```

Případně si stáhněte ZIP archiv z GitHubu, rozbalte jej a pomocí příkazu `cd` přejděte do rozbalené složky.

### 3. Vytvoření virtuálního prostředí

```powershell
py -m venv .venv
```

### 4. Aktivace virtuálního prostředí

```powershell
.\.venv\Scripts\Activate.ps1
```

Pokud PowerShell vypíše hlášení *„running scripts is disabled on this system“* (což je ve Windows výchozí nastavení), jednorázově povolte spouštění místních skriptů pro svůj uživatelský účet a poté aktivaci zopakujte:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Po zobrazení výzvy potvrďte volbu stisknutím `Y`. Toto nastavení se změní pouze pro váš uživatelský účet, nikoliv pro celý počítač.

Pokud vše proběhlo správně, příkazový řádek bude začínat textem `(.venv)`.

Nechcete měnit zásady spouštění? Použijte klasický Příkazový řádek (CMD), kde se žádné takové omezení neuplatňuje:

```bat
.venv\Scripts\activate.bat
```

Případně můžete aktivaci úplně přeskočit a vždy přímo spouštět Python z virtuálního prostředí (viz krok 7).

### 5. Instalace balíčků

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 6. Instalace Tesseractu (potřebná pouze pro OCR)

Psaní funguje i bez něj; tlačítko **OCR** jej však vyžaduje.

1. Stáhněte instalační program pro Windows z [verze UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki).
2. V instalačním programu otevřete **Additional language data** a zaškrtněte **Czech**.
3. Ponechte výchozí instalační složku `C:\Program Files\Tesseract-OCR`. Klávesník ji tam automaticky najde. Pokud jste zvolili jinou složku, přidejte ji do proměnné prostředí `PATH` a otevřete nový terminál.

Ověřte instalaci (výstup musí obsahovat `ces`):

```powershell
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --list-langs
```

### 7. Spuštění

```powershell
python Klavesnik.py
```

Při příštím spuštění otevřete PowerShell ve složce projektu a buď zopakujte krok 4 a spusťte výše uvedený příkaz, nebo proveďte obojí najednou bez aktivace virtuálního prostředí:

```powershell
.\.venv\Scripts\python.exe Klavesnik.py
```

Chcete-li aplikaci spustit bez zobrazení konzolového okna, použijte:

```powershell
.\.venv\Scripts\pythonw.exe Klavesnik.py
```

## Řešení problémů

| Problém | Řešení |
| --- | --- |
| `py` / `python` není rozpoznán jako příkaz | Znovu nainstalujte Python a ujistěte se, že je zaškrtnuta možnost **Add python.exe to PATH**. Poté otevřete nový terminál. |
| `Activate.ps1 cannot be loaded` | Spusťte příkaz `Set-ExecutionPolicy` z kroku 4 nebo použijte `activate.bat` v CMD. |
| `No module named tkinter` | Znovu spusťte instalační program Pythonu → *Modify* → povolte **tcl/tk and IDLE**. |
| `pip` selže při sestavování Pillow | Vaše verze Pythonu je novější než dostupné předkompilované balíčky; nainstalujte předchozí verzi Pythonu. |
| Chyba OCR týkající se Tesseractu nebo `ces` | Zopakujte krok 6 a ujistěte se, že byla zaškrtnuta čeština. |
| Do okna se nic nepíše | Windows blokuje zadávání vstupu do oken spuštěných s právy správce. Spusťte jako správce také Klávesník. |

## Poznámky

- Pouze Windows: zpracování DPI a snímání obrazovky jsou naprogramovány pro tento systém. Ostatní systémy nebyly testovány.
- OCR snímá pouze **primární monitor**.
- Psaní do jiných aplikací může být v rozporu s pravidly některých webových stránek, zkoušek a her. Používejte aplikaci zodpovědně.

## Soubory

| Soubor | Účel |
| --- | --- |
| `Klavesnik.py` | Grafické rozhraní a výběr oblasti obrazovky |
| `psani.py` | Plánování psaní, generování překlepů a časování |
| `ocr.py` | Rozhraní pro Tesseract a rekonstrukce textu |
| `requirements.txt` | Závislosti Pythonu |