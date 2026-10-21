import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import datetime
import os

# Автоматична регистрация на кирилишки шрифт за PDF
for path in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"]:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont('CustomFont', path))
            pdfmetrics.registerFont(TTFont('CustomFont-Bold', path))
            break
        except:
            pass

class ModernBudgetApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Family Budget & Savings Pro")
        self.root.geometry("860x880")
        self.root.minsize(780, 800)

        self.bg_color = "#F3F4F6"
        self.card_bg = "#FFFFFF"
        self.primary = "#2563EB"
        self.primary_hover = "#1D4ED8"
        self.accent_green = "#059669"
        self.text_dark = "#1F2937"
        self.text_muted = "#6B7280"
        self.border_color = "#E5E7EB"

        self.root.configure(bg=self.bg_color)

        main_container = tk.Frame(root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Заглавна карта
        header_frame = tk.Frame(main_container, bg=self.card_bg, padx=20, pady=12, highlightbackground=self.border_color, highlightthickness=1)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        title_lbl = tk.Label(header_frame, text="Семеен Финансов Мениджър & Инфлационен Анализ", font=('Segoe UI', 15, 'bold'), fg="#1E3A8A", bg=self.card_bg)
        title_lbl.pack(anchor="w")
        subtitle_lbl = tk.Label(header_frame, text="Бюджет, спестявания, инфлация в евро (€), инвестиционни съвети и бърз калкулатор", font=('Segoe UI', 9), fg=self.text_muted, bg=self.card_bg)
        subtitle_lbl.pack(anchor="w", pady=(2, 0))

        content_frame = tk.Frame(main_container, bg=self.bg_color)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Лява колона - Данни + Вграден калкулатор
        left_card = tk.Frame(content_frame, bg=self.card_bg, padx=15, pady=15, highlightbackground=self.border_color, highlightthickness=1)
        left_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        tk.Label(left_card, text="Въведете данни за месеца", font=('Segoe UI', 11, 'bold'), fg=self.text_dark, bg=self.card_bg).pack(anchor="w", pady=(0, 8))

        self.entries = {}
        fields = [
            ("Заплата на 1-ви член (ти):", "1500"),
            ("Работи ли партньорът/съпругата? (y/n):", "y"),
            ("Заплата на партньора (€):", "800"),
            ("Ипотека или наем (€):", "270"),
            ("Сметка за ток (€):", "70"),
            ("Сметка за вода (€):", "30"),
            ("Телефони и интернет (€):", "45"),
            ("Храна и супермаркет (€):", "450"),
            ("Други разходи (транспорт, ясла) (€):", "150"),
            ("Очаквана инфлация (% годишно):", "3.0")
        ]

        for label_text, default_val in fields:
            row_f = tk.Frame(left_card, bg=self.card_bg)
            row_f.pack(fill=tk.X, pady=2)
            
            lbl = tk.Label(row_f, text=label_text, font=('Segoe UI', 9), fg=self.text_dark, bg=self.card_bg, anchor="w")
            lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            ent = tk.Entry(row_f, font=('Segoe UI', 10), width=8, relief="flat", highlightthickness=1, highlightbackground=self.border_color, highlightcolor=self.primary)
            ent.insert(0, default_val)
            ent.pack(side=tk.RIGHT)
            self.entries[label_text] = ent

        # Бутони (Изчисли + PDF)
        btn_frame = tk.Frame(left_card, bg=self.card_bg)
        btn_frame.pack(fill=tk.X, pady=(12, 10))

        calc_btn = tk.Button(btn_frame, text="ИЗЧИСЛИ", font=('Segoe UI', 10, 'bold'), bg=self.primary, fg="white", activebackground=self.primary_hover, activeforeground="white", relief="flat", cursor="hand2", padx=8, pady=6, command=self.calculate)
        calc_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        pdf_btn = tk.Button(btn_frame, text="📄 PDF ОТЧЕТ", font=('Segoe UI', 10, 'bold'), bg=self.accent_green, fg="white", activebackground="#047857", activeforeground="white", relief="flat", cursor="hand2", padx=8, pady=6, command=self.export_pdf)
        pdf_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

        # --- ВГРАДЕН БЪРЗ КАЛКУЛАТОР ---
        calc_frame = tk.LabelFrame(left_card, text=" 🧮 Бърз калкулатор ", font=('Segoe UI', 9, 'bold'), fg=self.primary, bg=self.card_bg, padx=8, pady=6)
        calc_frame.pack(fill=tk.X, pady=(5, 0))

        calc_row = tk.Frame(calc_frame, bg=self.card_bg)
        calc_row.pack(fill=tk.X)

        self.calc_entry = tk.Entry(calc_row, font=('Consolas', 10), relief="flat", highlightthickness=1, highlightbackground=self.border_color, highlightcolor=self.primary)
        self.calc_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.calc_entry.bind("<Return>", lambda event: self.run_quick_calc())

        quick_btn = tk.Button(calc_row, text="=", font=('Segoe UI', 10, 'bold'), bg="#4B5563", fg="white", relief="flat", cursor="hand2", width=4, command=self.run_quick_calc)
        quick_btn.pack(side=tk.RIGHT)

        self.calc_result_lbl = tk.Label(calc_frame, text="Резултат: -", font=('Segoe UI', 9), fg=self.text_muted, bg=self.card_bg)
        self.calc_result_lbl.pack(anchor="w", pady=(3, 0))

        # Дясна колона - Резултати (пълен отчет + инфлация)
        right_card = tk.Frame(content_frame, bg=self.card_bg, padx=15, pady=15, highlightbackground=self.border_color, highlightthickness=1)
        right_card.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        tk.Label(right_card, text="Пълен Анализ & Спестявания", font=('Segoe UI', 11, 'bold'), fg=self.text_dark, bg=self.card_bg).pack(anchor="w", pady=(0, 10))

        self.result_text = tk.Text(right_card, height=31, width=38, font=('Consolas', 9), bg="#F8FAFC", fg=self.text_dark, relief="flat", padx=8, pady=8)
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        res_scroll = ttk.Scrollbar(right_card, orient="vertical", command=self.result_text.yview)
        res_scroll.pack(side=tk.RIGHT, fill="y")
        self.result_text.configure(yscrollcommand=res_scroll.set)

        self.calculate()

    def run_quick_calc(self):
        expression = self.calc_entry.get().strip()
        if not expression:
            return
        try:
            # Безопасно изчисляване само на математически изрази с числа и оператори (+, -, *, /, .)
            allowed_chars = set("0123456789+-*/. ()")
            if not all(c in allowed_chars for c in expression):
                raise ValueError("Невалидни символи")
            
            result = eval(expression)
            self.calc_result_lbl.config(text=f"Резултат: {result}", fg=self.accent_green)
        except Exception:
            self.calc_result_lbl.config(text="⚠️ Грешка в израза!", fg="#DC2626")

    def get_values(self):
        sal1 = float(self.entries["Заплата на 1-ви член (ти):"].get() or 0)
        has_partner = self.entries["Работи ли партньорът/съпругата? (y/n):"].get().strip().lower()
        sal2 = float(self.entries["Заплата на партньора (€):"].get() or 0) if has_partner == 'y' else 0.0
        
        mortgage = float(self.entries["Ипотека или наем (€):"].get() or 0)
        electricity = float(self.entries["Сметка за ток (€):"].get() or 0)
        water = float(self.entries["Сметка за вода (€):"].get() or 0)
        phone = float(self.entries["Телефони и интернет (€):"].get() or 0)
        food = float(self.entries["Храна и супермаркет (€):"].get() or 0)
        other = float(self.entries["Други разходи (транспорт, ясла) (€):"].get() or 0)
        inflation = float(self.entries["Очаквана инфлация (% годишно):"].get() or 3.0)

        total_income = sal1 + sal2
        total_expenses = mortgage + electricity + water + phone + food + other
        remaining = total_income - total_expenses

        return {
            "sal1": sal1, "has_partner": has_partner, "sal2": sal2,
            "mortgage": mortgage, "electricity": electricity, "water": water,
            "phone": phone, "food": food, "other": other,
            "inflation": inflation,
            "total_income": total_income, "total_expenses": total_expenses,
            "remaining": remaining
        }

    def calculate(self):
        try:
            d = self.get_values()
            
            s_10 = d["total_income"] * 0.10
            s_15 = d["total_income"] * 0.15
            s_20 = d["total_income"] * 0.20
            
            annual_savings_15 = s_15 * 12
            inf_rate = d["inflation"] / 100.0
            loss_1yr = annual_savings_15 * inf_rate

            report = []
            report.append("==========================================")
            report.append("       СЕМЕЕН ФИНАНСОВ БАЛАНС И АНАЛИЗ    ")
            report.append("==========================================")
            report.append(f" Общ месечен доход:        {d['total_income']:8.2f} €")
            report.append(f" Общо разходи и сметки:    {d['total_expenses']:8.2f} €")
            report.append("------------------------------------------")
            report.append(f" Остатък преди спестяване: {d['remaining']:8.2f} €")
            report.append("==========================================")
            report.append("\n ПРЕПОРЪЧИТЕЛНИ МЕСЕЧНИ СПЕСТЯВАНИЯ:")
            report.append(f" • Консервативно (10%):    {s_10:8.2f} €")
            report.append(f" • Препоръчително (15%):   {s_15:8.2f} €")
            report.append(f" • Амбициозно (20%):       {s_20:8.2f} €")
            report.append("==========================================")
            report.append(" ЕКСПЕРТЕН СЪВЕТ (БЮДЖЕТ):")
            
            if d['remaining'] <= 0:
                report.append(" ⚠️ ВНИМАНИЕ: Разходите надвишават доходите!")
            elif d['remaining'] >= s_15:
                pct = (d['remaining'] / d['total_income']) * 100
                report.append(f" ✅ Отлично! Остават ви {d['remaining']:.2f} € ({pct:.1f}%).")
                report.append(" Можете спокойно да отделяте 15-20% месечно.")
            elif d['remaining'] >= s_10:
                report.append(f" ⚠️ Остатъкът ви е {d['remaining']:.2f} €. Препоръчваме 10%.")
            else:
                report.append(f" ⚠️ Ограничен остатък. Започнете с 5%.")

            report.append("==========================================")
            report.append(f" ИНФЛАЦИЯ И ЗАЩИТА НА КАПИТАЛА ({d['inflation']}%):")
            report.append("==========================================")
            report.append(f" • Годишен кеш (при 15%):   {annual_savings_15:8.2f} €")
            report.append(f" • Загуба от инфлация за 1г.: -{loss_1yr:7.2f} €")
            report.append("------------------------------------------")
            report.append(" 💡 ИНВЕСТИЦИОНЕН СЪВЕТ ЗА СЕМЕЙСТВОТО:")
            report.append(" Парите в брой или валута губят стойност!")
            report.append(" 1. ФИЗИЧЕСКО ЗЛАТО: Най-сигурната защита")
            report.append("    срещу инфлация и валутни сътресения.")
            report.append(" 2. ETF фондове (напр. S&P 500): Перфектни")
            report.append("    за дългосрочно изграждане на капитал.")
            report.append(" 3. ДЦК: Държавни книжа с гаранция.")
            report.append("==========================================")

            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, "\n".join(report))

        except ValueError:
            messagebox.showerror("Грешка", "Моля, въвеждайте само валидни числа!")

    def export_pdf(self):
        try:
            d = self.get_values()
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF файлове", "*.pdf")],
                title="Запази финансов отчет като PDF",
                initialfile="semen_bjudhet_pylen_otchet.pdf"
            )
            if not file_path:
                return

            c = canvas.Canvas(file_path, pagesize=A4)
            width, height = A4

            c.setFont("CustomFont", 15)
            c.setFillColor(colors.HexColor("#1E3A8A"))
            c.drawString(50, height - 45, "СЕМЕЕН ФИНАНСОВ ОТЧЕТ И ИНФЛАЦИОНЕН АНАЛИЗ")

            c.setFont("CustomFont", 9)
            c.setFillColor(colors.HexColor("#6B7280"))
            date_str = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
            c.drawString(50, height - 60, f"Дата на генериране: {date_str}")

            c.setStrokeColor(colors.HexColor("#E5E7EB"))
            c.setLineWidth(1)
            c.line(50, height - 68, width - 50, height - 68)

            y = height - 90
            c.setFont("CustomFont", 11)
            c.setFillColor(colors.HexColor("#1F2937"))
            c.drawString(50, y, "1. ДОХОДИ И ПРИХОДИ")
            
            y -= 18
            c.setFont("CustomFont", 10)
            c.drawString(60, y, f"• Заплата на 1-ви член (ти): {d['sal1']:.2f} €")
            y -= 15
            if d['has_partner'] == 'y':
                c.drawString(60, y, f"• Заплата на партньора: {d['sal2']:.2f} €")
                y -= 15
            c.setFont("CustomFont", 10)
            c.drawString(60, y, f"Общ месечен нетен доход: {d['total_income']:.2f} €")

            y -= 26
            c.setFont("CustomFont", 11)
            c.setFillColor(colors.HexColor("#1F2937"))
            c.drawString(50, y, "2. МЕСЕЧНИ РАЗХОДИ И СМЕТКИ")

            expenses_list = [
                ("Ипотека / Наем", d['mortgage']),
                ("Сметка за ток", d['electricity']),
                ("Сметка за вода", d['water']),
                ("Телефони и интернет", d['phone']),
                ("Храна и супермаркет", d['food']),
                ("Други разходи (транспорт, ясла и др.)", d['other'])
            ]

            y -= 18
            c.setFont("CustomFont", 10)
            for name, val in expenses_list:
                c.drawString(60, y, f"• {name}:")
                c.drawRightString(width - 60, y, f"{val:.2f} €")
                y -= 15

            y -= 4
            c.setFont("CustomFont", 10)
            c.drawString(60, y, "Общо разходи:")
            c.drawRightString(width - 60, y, f"{d['total_expenses']:.2f} €")

            y -= 26
            c.setFont("CustomFont", 11)
            c.setFillColor(colors.HexColor("#1E3A8A"))
            c.drawString(50, y, "3. БАЛАНС И ПРЕПОРЪЧИТЕЛНИ СПЕСТЯВАНИЯ")

            s_10 = d['total_income'] * 0.10
            s_15 = d['total_income'] * 0.15
            s_20 = d['total_income'] * 0.20

            y -= 18
            c.setFont("CustomFont", 10)
            c.setFillColor(colors.HexColor("#1F2937"))
            c.drawString(60, y, f"• Остатък преди спестяване: {d['remaining']:.2f} €")
            y -= 15
            c.drawString(60, y, f"• Консервативно спестяване (10%): {s_10:.2f} € на месец")
            y -= 15
            c.drawString(60, y, f"• Препоръчително спестяване (15%): {s_15:.2f} € на месец")
            y -= 15
            c.drawString(60, y, f"• Амбициозно спестяване (20%): {s_20:.2f} € на месец")

            y -= 26
            c.setFont("CustomFont", 11)
            c.setFillColor(colors.HexColor("#DC2626"))
            c.drawString(50, y, f"4. ИНФЛАЦИЯ И ЗАЩИТА НА КАПИТАЛА ({d['inflation']}% ГОДИШНО)")

            annual_savings_15 = s_15 * 12
            inf_rate = d['inflation'] / 100.0
            loss_1yr = annual_savings_15 * inf_rate

            y -= 18
            c.setFont("CustomFont", 10)
            c.setFillColor(colors.HexColor("#1F2937"))
            c.drawString(60, y, f"• Годишно спестяване (при 15%): {annual_savings_15:.2f} €")
            y -= 15
            c.drawString(60, y, f"• Загуба на покупателна способност за 1г. в кеш/валута: -{loss_1yr:.2f} €")
            y -= 15
            c.drawString(60, y, "⚠️ Парите в брой или валута губят стойност с времето поради инфлацията.")

            y -= 24
            c.setFont("CustomFont", 11)
            c.setFillColor(colors.HexColor("#059669"))
            c.drawString(50, y, "5. ЕКСПЕРТНИ ИНВЕСТИЦИОННИ СЪВЕТИ")
            
            y -= 18
            c.setFont("CustomFont", 10)
            c.setFillColor(colors.HexColor("#1F2937"))
            c.drawString(60, y, "• Физическо злато: Най-добрият защитен актив срещу инфлация и валутни кризи.")
            y -= 15
            c.drawString(60, y, "• Диверсифицирани ETF фондове (напр. S&P 500): За дългосрочен растеж.")
            y -= 15
            c.drawString(60, y, "• Държавни ценни книжа (ДЦК): Нискорисков вариант за стабилност.")

            c.setFont("CustomFont", 8)
            c.setFillColor(colors.HexColor("#9CA3AF"))
            c.drawCentredString(width / 2, 25, "Генерирано от Семеен Финансов Мениджър • Всички суми са в евро (€)")

            c.save()
            messagebox.showinfo("Успех", f"Пълният финансов отчет е запазен в:\n{file_path}")

        except Exception as e:
            messagebox.showerror("Грешка", f"Възникна грешка при създаването на PDF:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernBudgetApp(root)
    root.mainloop()