import os
import tempfile
from fpdf import FPDF


# Colors (R, G, B)
COLOR_PRIMARY = (30, 64, 175)      # Blue
COLOR_DARK = (31, 41, 55)          # Dark gray
COLOR_MEDIUM = (75, 85, 99)        # Medium gray
COLOR_LIGHT_BG = (243, 244, 246)   # Light gray background
COLOR_ACCENT = (220, 38, 38)       # Red accent for action items
COLOR_GREEN = (22, 163, 74)        # Green for decisions


class MeetingPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)
        # Use built-in Helvetica (safe, no font file issues)
        self.set_font("Helvetica")

    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(*COLOR_MEDIUM)
            self.cell(0, 8, "Meeting Notes", align="L")
            self.cell(0, 8, f"Page {self.page_no()}", align="R", new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(200, 200, 200)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, "Generated with Meeting Notes to PDF", align="C")

    def add_title_section(self, data: dict):
        # Title
        self.set_font("Helvetica", "B", 22)
        self.set_text_color(*COLOR_PRIMARY)
        self.cell(0, 12, _safe_str(data.get("title", "Meeting Notes")), new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

        # Metadata line
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*COLOR_MEDIUM)
        parts = []
        date = data.get("date", "Not specified")
        if date and date != "Not specified":
            parts.append(f"Date: {date}")
        attendees = data.get("attendees", [])
        if attendees:
            parts.append(f"Attendees: {', '.join(attendees)}")
        if parts:
            self.cell(0, 6, "  |  ".join(parts), new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

        # Divider
        self.set_draw_color(*COLOR_PRIMARY)
        self.set_line_width(0.8)
        self.line(10, self.get_y(), 200, self.get_y())
        self.set_line_width(0.2)
        self.ln(6)

    def add_summary(self, summary: str):
        if not summary:
            return
        self._section_header("Summary")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*COLOR_DARK)
        self.multi_cell(0, 5.5, _safe_str(summary))
        self.ln(4)

    def add_discussion_points(self, points: list):
        if not points:
            return
        self._section_header("Discussion Points")
        for point in points:
            topic = point.get("topic", "Topic")
            details = point.get("details", "")

            # Topic header
            self.set_font("Helvetica", "B", 11)
            self.set_text_color(*COLOR_DARK)
            self.cell(5, 6, "-")
            self.cell(0, 6, _safe_str(topic), new_x="LMARGIN", new_y="NEXT")

            # Details
            if details:
                self.set_font("Helvetica", "", 10)
                self.set_text_color(*COLOR_MEDIUM)
                self.set_x(15)
                self.multi_cell(180, 5.5, _safe_str(details))
            self.ln(2)
        self.ln(2)

    def add_decisions(self, decisions: list):
        if not decisions:
            return
        self._section_header("Decisions")
        for decision in decisions:
            self.set_font("Helvetica", "", 10)
            self.set_text_color(*COLOR_GREEN)
            self.cell(5, 6, "+")
            self.set_text_color(*COLOR_DARK)
            self.multi_cell(180, 5.5, _safe_str(decision))
            self.ln(1)
        self.ln(2)

    def add_action_items(self, actions: list):
        if not actions:
            return
        self._section_header("Action Items")

        # Table header
        self.set_fill_color(*COLOR_LIGHT_BG)
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*COLOR_DARK)
        self.cell(75, 7, "  Task", fill=True, border=1)
        self.cell(45, 7, "  Owner", fill=True, border=1)
        self.cell(45, 7, "  Deadline", fill=True, border=1)
        self.ln()

        self.set_font("Helvetica", "", 9)
        for i, action in enumerate(actions):
            bg = (255, 255, 255) if i % 2 == 0 else COLOR_LIGHT_BG
            self.set_fill_color(*bg)
            self.set_text_color(*COLOR_DARK)

            task = _safe_str(action.get("task", ""))
            owner = _safe_str(action.get("owner", "Unassigned"))
            deadline = _safe_str(action.get("deadline", "Not specified"))

            # Calculate row height based on task length
            lines = self.multi_cell(75, 5, task, dry_run=True, output="LINES")
            row_h = max(7, len(lines) * 5 + 2)

            y_start = self.get_y()
            x_start = self.get_x()

            self.cell(75, row_h, "", border=1, fill=True)
            self.cell(45, row_h, "", border=1, fill=True)
            self.cell(45, row_h, "", border=1, fill=True)

            # Write text inside cells
            self.set_xy(x_start + 2, y_start + 1)
            self.multi_cell(71, 5, task)

            self.set_xy(x_start + 77, y_start + 1)
            self.cell(41, 5, owner)

            self.set_xy(x_start + 122, y_start + 1)
            self.cell(41, 5, deadline)

            self.set_xy(x_start, y_start + row_h)

        self.ln(4)

    def add_next_steps(self, steps: list):
        if not steps:
            return
        self._section_header("Next Steps")
        for i, step in enumerate(steps, 1):
            self.set_font("Helvetica", "", 10)
            self.set_text_color(*COLOR_PRIMARY)
            self.cell(8, 6, f"{i}.")
            self.set_text_color(*COLOR_DARK)
            self.multi_cell(177, 5.5, _safe_str(step))
            self.ln(1)
        self.ln(2)

    def _section_header(self, title: str):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*COLOR_PRIMARY)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 80, self.get_y())
        self.ln(4)


def _safe_str(val) -> str:
    """Ensure value is a clean string without problematic characters."""
    if val is None:
        return ""
    s = str(val)
    # Replace curly quotes and dashes with ASCII equivalents
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace("\u2026", "...")
    return s


def generate_pdf(data: dict) -> str:
    """Generate a formatted PDF from structured meeting data. Returns file path."""
    pdf = MeetingPDF()
    pdf.add_page()

    pdf.add_title_section(data)
    pdf.add_summary(data.get("summary", ""))
    pdf.add_discussion_points(data.get("discussion_points", []))
    pdf.add_decisions(data.get("decisions", []))
    pdf.add_action_items(data.get("action_items", []))
    pdf.add_next_steps(data.get("next_steps", []))

    # Save to temp file
    title = _safe_str(data.get("title", "meeting_notes")).replace(" ", "_").replace("/", "-")
    filename = f"{title}.pdf"
    filepath = os.path.join(tempfile.gettempdir(), filename)
    pdf.output(filepath)
    return filepath
