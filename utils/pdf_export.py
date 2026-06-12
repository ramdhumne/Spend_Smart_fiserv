"""
PDF Export Module for Spend Smart
Generates downloadable PDF summary reports.
"""
from fpdf import FPDF
import io
import tempfile


def sanitize(text):
    """Replace unicode characters unsupported by Helvetica."""
    return str(text).replace("₹", "Rs.").replace("→", "->").encode("latin-1", "replace").decode("latin-1")


class SpendSmartPDF(FPDF):
    """Custom PDF class with header/footer."""

    def header(self):
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(37, 99, 235)
        self.cell(0, 12, "Spend Smart", new_x="LMARGIN", new_y="NEXT", align="L")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(100, 116, 139)
        self.cell(0, 5, "Personalized Saving Suggestion Report", new_x="LMARGIN", new_y="NEXT")
        self.line(10, self.get_y() + 2, 200, self.get_y() + 2)
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(30, 41, 59)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def key_value(self, key, value):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(71, 85, 105)
        self.cell(60, 7, key, new_x="END")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 41, 59)
        self.cell(0, 7, str(value), new_x="LMARGIN", new_y="NEXT")


def generate_pdf(summary, cat_breakdown, recommendations, sim_result=None):
    """
    Generate a complete PDF report.
    Returns bytes buffer.
    """
    pdf = SpendSmartPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)

    # --- Spending Overview ---
    pdf.section_title("1. Spending Overview")
    pdf.key_value("Total Spend:", f"Rs. {summary['total_spend']:,.0f}")
    pdf.key_value("Avg Daily Spend:", f"Rs. {summary['avg_daily_spend']:,.0f}")
    pdf.key_value("Total Transactions:", str(summary["num_transactions"]))
    pdf.key_value("Analysis Period:", f"{summary['date_range_days']} days")
    pdf.key_value("Top Category:", summary["top_category"])
    pdf.key_value("Top Merchant:", summary["top_merchant"])
    pdf.ln(6)

    # --- Category Breakdown Table ---
    pdf.section_title("2. Category Breakdown")
    # Table header
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(37, 99, 235)
    pdf.set_text_color(255, 255, 255)
    col_widths = [55, 45, 45, 40]
    headers = ["Category", "Total Spend", "Transactions", "% of Total"]
    for i, h in enumerate(headers):
        pdf.cell(col_widths[i], 8, h, border=1, fill=True, align="C")
    pdf.ln()

    # Table rows
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(30, 41, 59)
    for _, row in cat_breakdown.iterrows():
        pdf.set_fill_color(248, 250, 252)
        fill = _ % 2 == 0
        pdf.cell(col_widths[0], 7, str(row["Category"]), border=1, fill=fill)
        pdf.cell(col_widths[1], 7, f"Rs. {row['Total Spend']:,.0f}", border=1, fill=fill, align="R")
        pdf.cell(col_widths[2], 7, str(int(row["Transactions"])), border=1, fill=fill, align="C")
        pdf.cell(col_widths[3], 7, f"{row['Percentage']}%", border=1, fill=fill, align="C")
        pdf.ln()
    pdf.ln(6)

    # --- Recommendations ---
    pdf.section_title("3. Saving Recommendations")
    total_potential = 0
    for i, rec in enumerate(recommendations, 1):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(37, 99, 235)
        # Strip emoji for PDF compatibility
        title_text = f"{i}. {rec['title']}"
        pdf.cell(0, 7, title_text, new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(71, 85, 105)
        pdf.multi_cell(0, 5, sanitize(rec["description"]))
        pdf.set_font("Helvetica", "I", 9)
        pdf.cell(0, 5, sanitize(f"Action: {rec['action']}"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(34, 197, 94)
        pdf.cell(0, 7, f"Potential Saving: Rs. {rec['potential_saving']:,.0f}/month", new_x="LMARGIN", new_y="NEXT")
        total_potential += rec["potential_saving"]
        pdf.ln(3)

    # --- Total Savings ---
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(34, 197, 94)
    pdf.cell(0, 10, f"Total Potential Savings: Rs. {total_potential:,.0f}/month", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(37, 99, 235)
    pdf.cell(0, 8, f"Annual Projection: Rs. {total_potential * 12:,.0f}/year", new_x="LMARGIN", new_y="NEXT")

    # --- Simulator results ---
    if sim_result:
        pdf.add_page()
        pdf.section_title("4. Savings Simulation")
        pdf.key_value("Current Monthly Spend:", f"Rs. {sim_result['current_total']:,.0f}")
        pdf.key_value("Projected New Spend:", f"Rs. {sim_result['new_total']:,.0f}")
        pdf.key_value("Monthly Savings:", f"Rs. {sim_result['total_savings']:,.0f}")
        pdf.key_value("Annual Savings:", f"Rs. {sim_result['annual_savings']:,.0f}")
        pdf.key_value("Savings Percentage:", f"{sim_result['savings_pct']}%")

    # --- Output ---
    return bytes(pdf.output())
