import tkinter as tk
from tkinter import messagebox
import datetime

# ==========================================================
# 1. ČÁST: OOP DATA (HIERARCHIE PRODUKTŮ)
# ==========================================================

class Produkt:
    def __init__(self, nazev, cena):
        self.nazev = nazev
        self.cena = cena

    def ikona(self):
        return "📦"

class Telefon(Produkt):
    def ikona(self):
        return "📱"

class Notebook(Produkt):
    def ikona(self):
        return "💻"

class Televize(Produkt):
    def ikona(self):
        return "📺"

class Konzole(Produkt):
    def ikona(self):
        return "🎮"

class Prislusenstvi(Produkt):
    def ikona(self):
        return "🎧"

# ==========================================================
# 2. ČÁST: LOGIKA KOŠÍKU (BACKEND)
# ==========================================================

class Kosik:
    def __init__(self):
        self.obsah = [] 

    def pridat(self, produkt):
        self.obsah.append(produkt)

    def odebrat(self, index):
        if 0 <= index < len(self.obsah):
            self.obsah.pop(index)

    def celkova_cena(self):
        """Vrátí konečnou cenu k zaplacení (s DPH)."""
        return sum(p.cena for p in self.obsah)
    
    def cena_bez_dph(self):
        """Vypočítá základ daně (Cena / 1.21)."""
        return self.celkova_cena() / 1.21

    def samotne_dph(self):
        """Vypočítá pouze hodnotu DPH."""
        return self.celkova_cena() - self.cena_bez_dph()

# ==========================================================
# 3. ČÁST: VEDLEJŠÍ OKNA (KATEGORIE, POKLADNA, ÚČTENKA)
# ==========================================================

class OknoKategorie(tk.Toplevel):
    def __init__(self, rodic, nazev, seznam_zbozi, aplikace):
        super().__init__(rodic)
        self.title(f"Kategorie: {nazev}")
        self.geometry("600x600")
        self.aplikace = aplikace 

        tk.Label(self, text=f"Výběr: {nazev}", font=("Segoe UI", 16, "bold"), bg="#f0f0f0", pady=10).pack(fill="x")

        canvas = tk.Canvas(self)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

        radek = 0
        sloupec = 0
        
        for p in seznam_zbozi:
            karta = tk.LabelFrame(scrollable_frame, text="", padx=10, pady=10, bg="white", relief="raised")
            karta.grid(row=radek, column=sloupec, padx=10, pady=10, sticky="nsew")

            tk.Label(karta, text=p.ikona(), font=("Arial", 30), bg="white").pack()
            tk.Label(karta, text=p.nazev, font=("Arial", 11, "bold"), bg="white", wraplength=150).pack(pady=5)
            # Cena s DPH
            tk.Label(karta, text=f"{p.cena} Kč", font=("Arial", 12), fg="#d32f2f", bg="white").pack()

            btn = tk.Button(karta, text="Do košíku", bg="#4caf50", fg="white", font=("Arial", 10, "bold"),
                            command=lambda x=p: self.vlozit(x))
            btn.pack(pady=5, fill="x")

            sloupec += 1
            if sloupec > 1:
                sloupec = 0
                radek += 1

    def vlozit(self, produkt):
        self.aplikace.pridat_do_kosiku(produkt)
        puvodni_titulek = self.title()
        self.title(f"✅ Přidáno: {produkt.nazev}")
        self.after(2000, lambda: self.title(puvodni_titulek))


class OknoUctenka(tk.Toplevel):
    def __init__(self, rodic, text_uctenky, aplikace):
        super().__init__(rodic)
        self.title("Vaše Účtenka")
        self.geometry("450x650")
        self.aplikace = aplikace

        tk.Label(self, text="Doklad o zaplacení", font=("Arial", 16, "bold")).pack(pady=10)

        self.text_area = tk.Text(self, font=("Courier", 10), width=45, height=30, padx=10, pady=10)
        self.text_area.pack(pady=10)
        self.text_area.insert(tk.END, text_uctenky)
        self.text_area.config(state="disabled")

        tk.Button(self, text="Zavřít", command=self.zavrit_a_resetovat, 
                  bg="green", fg="white", font=("Arial", 12, "bold")).pack(pady=10, fill="x", padx=20)

    def zavrit_a_resetovat(self):
        self.aplikace.restartovat_aplikaci()
        self.destroy()


class OknoPokladna(tk.Toplevel):
    def __init__(self, rodic, kosik, aplikace):
        super().__init__(rodic)
        self.title("Pokladna a Platba")
        self.geometry("450x700")
        self.aplikace = aplikace
        self.kosik_ref = kosik
        
        # --- OPRAVENÁ LOGIKA DPH ---
        celkova_s_dph = kosik.celkova_cena() # To, co vidí zákazník
        cena_bez = kosik.cena_bez_dph()      # Základ
        dph = kosik.samotne_dph()            # Daň

        frame_uctenka = tk.LabelFrame(self, text="Souhrn k úhradě", padx=10, pady=10)
        frame_uctenka.pack(fill="x", padx=10, pady=10)
        
        # Zobrazujeme rozpad ceny
        tk.Label(frame_uctenka, text=f"Základ daně: {int(cena_bez)} Kč").pack(anchor="w")
        tk.Label(frame_uctenka, text=f"DPH (21%): {int(dph)} Kč").pack(anchor="w")
        tk.Label(frame_uctenka, text="-------------------").pack(anchor="w")
        tk.Label(frame_uctenka, text=f"CELKEM K ÚHRADĚ: {int(celkova_s_dph)} Kč", 
                 font=("Arial", 16, "bold"), fg="red").pack(pady=5)

        frame_udaje = tk.LabelFrame(self, text="Fakturační údaje (Povinné)", padx=10, pady=10)
        frame_udaje.pack(fill="x", padx=10)

        tk.Label(frame_udaje, text="Jméno a Příjmení:").pack(anchor="w")
        self.entry_jmeno = tk.Entry(frame_udaje)
        self.entry_jmeno.pack(fill="x", pady=2)

        tk.Label(frame_udaje, text="Ulice a Číslo:").pack(anchor="w")
        self.entry_adresa = tk.Entry(frame_udaje)
        self.entry_adresa.pack(fill="x", pady=2)

        tk.Label(frame_udaje, text="Město:").pack(anchor="w")
        self.entry_mesto = tk.Entry(frame_udaje)
        self.entry_mesto.pack(fill="x", pady=2)

        tk.Label(frame_udaje, text="PSČ (jen čísla):").pack(anchor="w")
        self.entry_psc = tk.Entry(frame_udaje)
        self.entry_psc.pack(fill="x", pady=2)

        tk.Label(frame_udaje, text="Email (@):").pack(anchor="w")
        self.entry_email = tk.Entry(frame_udaje)
        self.entry_email.pack(fill="x", pady=2)

        tk.Label(frame_udaje, text="Telefon:").pack(anchor="w")
        self.entry_telefon = tk.Entry(frame_udaje)
        self.entry_telefon.pack(fill="x", pady=2)

        tk.Button(self, text="ZÁVAZNĚ OBJEDNAT", command=self.validovat_a_dokoncit, 
                  bg="green", fg="white", font=("Arial", 12, "bold"), pady=10).pack(fill="x", padx=10, pady=20)

    def validovat_a_dokoncit(self):
        jmeno = self.entry_jmeno.get()
        adresa = self.entry_adresa.get()
        mesto = self.entry_mesto.get()
        psc = self.entry_psc.get()
        email = self.entry_email.get()
        telefon = self.entry_telefon.get()

        if not jmeno or not adresa or not mesto:
            messagebox.showwarning("Chyba", "Musíte vyplnit Jméno, Adresu a Město!")
            return
        if "@" not in email or "." not in email:
            messagebox.showerror("Chyba", "Zadejte platný email!")
            return
        if not psc.isdigit() or len(psc) != 5:
            messagebox.showerror("Chyba", "PSČ musí obsahovat přesně 5 číslic!")
            return
        if len(telefon) < 9:
            messagebox.showerror("Chyba", "Telefonní číslo je příliš krátké!")
            return

        text_uctenky = self.generovat_text_uctenky(jmeno)
        self.destroy()
        OknoUctenka(self.aplikace, text_uctenky, self.aplikace)

    def generovat_text_uctenky(self, zakaznik):
        cas = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = []
        lines.append("========================================")
        lines.append("           E-SHOP ELEKTRONIKA           ")
        lines.append("========================================")
        lines.append(f"Datum: {cas}")
        lines.append(f"Zákazník: {zakaznik}")
        lines.append("----------------------------------------")
        lines.append("POLOŽKY:")
        for polozka in self.kosik_ref.obsah:
            lines.append(f" - {polozka.nazev} ({polozka.cena} Kč)")
        lines.append("----------------------------------------")
        
        # Výpočty pro text účtenky
        celkova = self.kosik_ref.celkova_cena()
        zaklad = self.kosik_ref.cena_bez_dph()
        dph = self.kosik_ref.samotne_dph()

        lines.append(f"Základ daně:   {int(zaklad)} Kč")
        lines.append(f"DPH (21%):     {int(dph)} Kč")
        lines.append("========================================")
        lines.append(f"CELKEM K ÚHRADĚ: {int(celkova)} Kč")
        lines.append("========================================")
        lines.append("\n        Děkujeme za váš nákup!        ")
        return "\n".join(lines)

# ==========================================================
# 4. ČÁST: HLAVNÍ APLIKACE (MAIN WINDOW)
# ==========================================================

class HlavniAplikace(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("E-SHOP ELEKTRONIKA") 
        self.geometry("1000x700")
        self.kosik = Kosik()

        self.kategorie_data = {
            "Telefony": [
                Telefon("iPhone 15 Pro", 29990), Telefon("Samsung Galaxy S24", 23990),
                Telefon("Xiaomi 14", 19990), Telefon("Google Pixel 8", 17990), 
                Telefon("Nothing Phone (2)", 14990), Telefon("Motorola Edge 40", 8990),
                Telefon("iPhone SE 2022", 10990), Telefon("Samsung A54", 8490)
            ],
            "Notebooky": [
                Notebook("MacBook Air M2", 32990), Notebook("MacBook Pro 14", 49990),
                Notebook("Lenovo Legion 5", 28990), Notebook("Dell XPS 13", 45990), 
                Notebook("Asus ROG Zephyrus", 38990), Notebook("HP Pavilion 15", 15990),
                Notebook("Acer Nitro 5", 18990), Notebook("Microsoft Surface", 24990)
            ],
            "Televize": [
                Televize("Samsung OLED 55\"", 34990), Televize("LG 65\" 4K UHD", 18990),
                Televize("Sony Bravia XR", 42990), Televize("Philips Ambilight", 22990), 
                Televize("TCL QLED 50\"", 11990), Televize("Hisense 4K", 9990)
            ],
            "Herní Konzole": [
                Konzole("PlayStation 5 Slim", 11990), Konzole("Xbox Series X", 12990),
                Konzole("Nintendo Switch OLED", 8490), Konzole("Steam Deck 512GB", 14990), 
                Konzole("ASUS ROG Ally", 16990), Konzole("PlayStation VR2", 13990)
            ],
            "Příslušenství": [
                Prislusenstvi("AirPods Pro 2", 6790), Prislusenstvi("Apple Watch 9", 10990),
                Prislusenstvi("Herní myš Logitech", 1490), Prislusenstvi("Klávesnice Razer", 2990), 
                Prislusenstvi("JBL Reproduktor", 3290), Prislusenstvi("Powerbanka 20k", 990),
                Prislusenstvi("HDMI Kabel 2m", 190), Prislusenstvi("USB-C Hub", 1290)
            ]
        }

        # --- GUI ROZLOŽENÍ ---
        tk.Label(self, text="⚡ E-SHOP ELEKTRONIKA ⚡", font=("Segoe UI", 24, "bold"), fg="#0d47a1").pack(pady=15)

        main_frame = tk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=20)

        # LEVÁ STRANA
        frame_left = tk.LabelFrame(main_frame, text="Kategorie zboží", padx=10, pady=10, font=("Arial", 11, "bold"))
        frame_left.pack(side=tk.LEFT, fill="both", expand=True)

        for nazev_kat, zbozi in self.kategorie_data.items():
            ikona_kat = zbozi[0].ikona() 
            btn = tk.Button(frame_left, text=f"{ikona_kat} {nazev_kat}", 
                            font=("Arial", 12), pady=10, bg="#e3f2fd",
                            command=lambda n=nazev_kat, z=zbozi: self.otevrit_kategorii(n, z))
            btn.pack(fill="x", pady=5)

        # PRAVÁ STRANA
        frame_right = tk.LabelFrame(main_frame, text="Váš Košík", padx=10, pady=10, font=("Arial", 11, "bold"))
        frame_right.pack(side=tk.RIGHT, fill="both", expand=True)

        scrollbar = tk.Scrollbar(frame_right)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        
        self.listbox = tk.Listbox(frame_right, font=("Consolas", 10), yscrollcommand=scrollbar.set)
        self.listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)

        btn_odebrat = tk.Button(frame_right, text="❌ Odebrat označené", command=self.odebrat_polozku, bg="#ffcdd2")
        btn_odebrat.pack(fill="x", pady=5)

        self.lbl_total = tk.Label(frame_right, text="Celkem: 0 Kč", font=("Arial", 16, "bold"), fg="#2e7d32")
        self.lbl_total.pack(pady=10)

        btn_platit = tk.Button(frame_right, text="💳 PŘEJÍT K PLATBĚ", command=self.otevrit_pokladnu, 
                               bg="#c8e6c9", font=("Arial", 12, "bold"), pady=15)
        btn_platit.pack(fill="x", pady=5)

    def otevrit_kategorii(self, nazev, zbozi):
        OknoKategorie(self, nazev, zbozi, self)

    def pridat_do_kosiku(self, produkt):
        self.kosik.pridat(produkt)
        self.refresh_kosik()

    def odebrat_polozku(self):
        vyber = self.listbox.curselection()
        if vyber:
            index = vyber[0]
            self.kosik.odebrat(index)
            self.refresh_kosik()
        else:
            messagebox.showwarning("Pozor", "Nic není označeno!")

    def otevrit_pokladnu(self):
        if not self.kosik.obsah:
            messagebox.showwarning("Chyba", "Košík je prázdný!")
            return
        OknoPokladna(self, self.kosik, self)

    def refresh_kosik(self):
        self.listbox.delete(0, tk.END)
        for item in self.kosik.obsah:
            self.listbox.insert(tk.END, f"{item.ikona()} {item.nazev} ({item.cena} Kč)")
        self.lbl_total.config(text=f"Celkem: {self.kosik.celkova_cena()} Kč")

    def restartovat_aplikaci(self):
        self.kosik = Kosik()
        self.refresh_kosik()