"""Build the two-page Lecture 15 worksheet. Run with Python and ReportLab."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "lectures/lecture-15/cypher-worksheet.pdf"
FIRST_RESULTS = OUTPUT.with_name("neo4j-first-results.png")
BROWSER = "https://demo.neo4jlabs.com:7473/browser/?dbms=neo4j://movies@demo.neo4jlabs.com&db=movies"
PAGE_WIDTH, PAGE_HEIGHT = letter
LEFT, RIGHT = 48, PAGE_WIDTH - 48
WIDTH = RIGHT - LEFT
INK = colors.HexColor("#1d2c29")
GREEN = colors.HexColor("#28574c")
RUST = colors.HexColor("#914027")
MUTED = colors.HexColor("#46534f")
RULE = colors.HexColor("#b8c4bd")
CODE_BG = colors.HexColor("#f2f5f1")


class Worksheet:
    def __init__(self, output):
        self.pdf = Canvas(str(output), pagesize=letter, invariant=True, pageCompression=True)
        self.pdf.setTitle("The double-feature challenge | A first Cypher worksheet")
        self.pdf.setAuthor("Advanced Databases for Data Science")
        self.pdf.setCreator("Advanced Databases for Data Science")
        self.pdf.setSubject("A group exercise with the public Neo4j Movies database")
        self.y = 0

    def start(self, number, title):
        c = self.pdf
        c.setFillColor(GREEN)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(LEFT, 754, "ADVANCED DATABASES  /  LECTURE 15")
        c.drawRightString(RIGHT, 754, "CYPHER GROUP WORKSHEET")
        self.rule(743)
        c.setFillColor(INK)
        c.setFont("Times-Bold", 30)
        c.drawString(LEFT, 705, title)
        self.y = 690
        self.rule(40)
        c.setFont("Helvetica", 9)
        c.setFillColor(MUTED)
        c.drawString(LEFT, 24, "The double-feature challenge")
        c.drawRightString(RIGHT, 24, f"{number} / 2")

    def rule(self, y):
        self.pdf.setStrokeColor(RULE)
        self.pdf.setLineWidth(.7)
        self.pdf.line(LEFT, y, RIGHT, y)

    def paragraph(self, text, gap=7, size=11, leading=15, x=LEFT, width=WIDTH):
        style = ParagraphStyle("body", fontName="Helvetica", fontSize=size,
                               textColor=INK, leading=leading, alignment=TA_LEFT)
        paragraph = Paragraph(text, style)
        _, height = paragraph.wrap(width, PAGE_HEIGHT)
        paragraph.drawOn(self.pdf, x, self.y - height)
        self.y -= height + gap

    def heading(self, step, title):
        self.y -= 7
        self.pdf.setFillColor(RUST)
        self.pdf.setFont("Helvetica-Bold", 10)
        self.pdf.drawString(LEFT, self.y - 13, step)
        self.pdf.setFillColor(INK)
        self.pdf.setFont("Times-Bold", 18)
        self.pdf.drawString(LEFT + 22, self.y - 14, title)
        self.y -= 23

    def query(self, lines, width=WIDTH):
        c = self.pdf
        height = 15 + 14 * len(lines)
        c.setFillColor(CODE_BG)
        c.roundRect(LEFT, self.y - height, width, height, 4, stroke=0, fill=1)
        text = c.beginText(LEFT + 13, self.y - 17)
        text.setFont("Courier", 11)
        text.setLeading(14)
        text.setFillColor(INK)
        for line in lines:
            text.textLine(line)
        c.drawText(text)
        self.y -= height + 7

    def query_with_prompt(self, lines, prompt):
        top = self.y
        code_width, gutter = 235, 14
        self.query(lines, width=code_width)
        below_code = self.y
        self.y = top
        self.paragraph(prompt, leading=13, x=LEFT + code_width + gutter,
                       width=WIDTH - code_width - gutter)
        self.y = min(below_code, self.y)

    def first_result_figure(self):
        shot = ImageReader(str(FIRST_RESULTS))
        pixels_wide, pixels_high = shot.getSize()
        height = WIDTH * pixels_high / pixels_wide
        self.pdf.drawImage(shot, LEFT, self.y - height, width=WIDTH, height=height)

        # Magnify row 1 in the empty part of the Table panel for printed copies.
        # The source rectangle uses pixels measured from the screenshot's top left.
        src_x, src_y, src_w, src_h = 920, 474, 310, 72
        x, y = LEFT + 299, self.y - 94
        scale = 132 / src_w
        w, h = src_w * scale, src_h * scale
        c = self.pdf
        c.saveState()
        c.setFillColor(CODE_BG)
        c.roundRect(x - 2, y - 2, w + 4, h + 16, 3, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x + 4, y + h + 3, "Row 1 enlarged")
        window = c.beginPath()
        window.rect(x, y, w, h)
        c.clipPath(window, stroke=0)
        c.drawImage(shot, x - src_x * scale, y - (pixels_high - src_y - src_h) * scale,
                    width=pixels_wide * scale, height=pixels_high * scale)
        c.restoreState()

        self.y -= height + 4
        self.paragraph("Predict what row 1 will show if you replace <i>The Matrix</i> with an invented title. Run your edit in <b>Table</b> view.",
                       size=10, leading=13, gap=4)

    def entry(self, x, baseline, width, name, label):
        self.pdf.setFillColor(MUTED)
        self.pdf.setFont("Helvetica-Bold", 9.5)
        self.pdf.drawString(x, baseline + 7, label)
        self.pdf.acroForm.textfield(
            name=name, tooltip=label, x=x, y=baseline - 16,
            width=width, height=20, fontName="Helvetica", fontSize=11,
            fillColor=colors.white, textColor=INK, borderColor=RULE,
            borderWidth=.7, borderStyle="underlined", annotationFlags="print",
        )

    def fields(self, *entries):
        gap = 22
        width = (WIDTH - gap * (len(entries) - 1)) / len(entries)
        for i, (name, label) in enumerate(entries):
            self.entry(LEFT + i * (width + gap), self.y - 12, width, name, label)
        self.y -= 38

    def credit_diagram(self):
        """Both arrows leave the actor. Students supply the two missing names."""
        c = self.pdf
        top = self.y
        for x, width in [(LEFT, 92), (LEFT + 153, 125), (LEFT + 339, WIDTH - 339)]:
            c.setStrokeColor(RULE)
            c.roundRect(x, top - 40, width, 40, 4, stroke=1, fill=0)
        c.setFillColor(INK)
        c.setFont("Times-Bold", 14)
        c.drawCentredString(LEFT + 46, top - 25, "The Matrix")
        self.entry(LEFT + 159, top - 20, 113, "bridge", "Shared actor")
        self.entry(LEFT + 345, top - 20, WIDTH - 351, "second_feature", "Second feature")
        for start, end in [(LEFT + 153, LEFT + 92), (LEFT + 278, LEFT + 339)]:
            back = 5 if start > end else -5
            y = top - 24
            c.setStrokeColor(GREEN)
            c.setFillColor(GREEN)
            c.setLineWidth(1.2)
            c.line(start, y, end, y)
            c.line(end, y, end + back, y + 3)
            c.line(end, y, end + back, y - 3)
            c.setFont("Courier", 8.5)
            c.drawCentredString((start + end) / 2, y + 6, "ACTED_IN")
        self.y -= 49

    def finish(self):
        if self.y < 44:
            raise ValueError(f"Page content reaches the footer at {self.y:.1f} pt")
        self.pdf.showPage()


def first_page(w):
    w.start(1, "The double-feature challenge")
    w.paragraph("In Neo4j’s Movies graph, each <b>node</b> represents a person or film. An <b>ACTED_IN</b> arrow points from Keanu Reeves to <i>The Matrix</i>. "
                "Find a second film for your club that shares an actor with <i>The Matrix</i>.", gap=5, leading=14)
    w.paragraph("<b>Teams of 2 or 3 · About 20 minutes.</b> One person runs each query, one predicts the result, and one records the evidence. "
                "In pairs, share the last two jobs.", gap=5, leading=14)
    w.paragraph(f'<b>Connect.</b> <a href="{escape(BROWSER)}" color="#28574c"><u>Open the Movies database</u></a>. '
                'On paper, visit <b>demo.neo4jlabs.com</b> and select <b>movies</b>. '
                'Enter <font name="Courier">movies</font> for both username and password. Select <b>Connect</b>. '
                'Wait for <b>movies</b> in the database menu.', gap=5, leading=14)
    w.heading("1", "Make the editor say a title")
    w.query_with_prompt(["RETURN 'The Matrix'"],
                        "In Cypher, <b>RETURN</b> tells the database what to show. Select <b>Run</b>. Compare your result with row 1 below.")
    w.first_result_figure()
    w.fields(("echo", "Would this result prove your invented film is in the database? Why?"))
    w.heading("2", "Find one movie in the database")
    w.query_with_prompt(["MATCH (movie:Movie)", "RETURN movie", "LIMIT 1"],
                        "<b>MATCH</b> finds a pattern. Here, <b>movie</b> refers to a node with the <b>Movie</b> label. "
                        "<b>LIMIT 1</b> asks for one result. In <b>Graph</b>, select the node to read its title.")
    w.fields(("sample_title", "Which title did your team get?"))
    w.heading("3", "Find the film your club booked")
    w.query_with_prompt(["MATCH (movie:Movie)", 'WHERE movie.title = "The Matrix"', "RETURN movie"],
                        "Predict the film. <b>WHERE</b> keeps nodes whose <b>title</b> matches the quoted text. "
                        "Run the query. Select the movie node and find its <b>released</b> property.")
    w.fields(("year", "Release year"), ("property_query", "What could you return to show only that year?"))
    w.finish()


def second_page(w):
    w.start(2, "Follow the credits")
    w.paragraph("Switch roles. Keep the same starting film. Can you use its cast list to find a second feature?")
    w.heading("4", "Follow one acting credit")
    w.query(["MATCH path = (movie:Movie)<-[:ACTED_IN]-(actor:Person)",
             'WHERE movie.title = "The Matrix"', "RETURN path"])
    w.paragraph("A <b>hop</b> crosses one relationship. Each <b>ACTED_IN</b> arrow points from a person to a movie. "
                "<b>path</b> names the matched nodes and their arrow. Which node will have several arrows pointing to it?")
    w.paragraph("Run the query. Select <b>Graph</b>. Choose one actor. Select that actor’s arrow and read its <b>roles</b> property.")
    w.fields(("actor", "Actor"), ("role", "Role on this credit"))
    w.heading("5", "Follow the same actor to a second movie")
    w.query(["MATCH path = (movie:Movie)<-[:ACTED_IN]-(actor:Person)",
             "                          -[:ACTED_IN]->(other:Movie)",
             'WHERE movie.title = "The Matrix" AND other <> movie',
             "RETURN path"])
    w.paragraph("The new arrow uses the same <b>actor</b>. <b>other &lt;&gt; movie</b> keeps the two film nodes different. "
                "Predict whether two actors could lead to the same film. Run the query. Trace one complete path in <b>Graph</b>.")
    w.heading("6", "Pitch your double feature")
    w.paragraph("Choose a second film from the graph. For an extra challenge, pick one outside the Matrix series. "
                "Fill in the missing names on your double bill.")
    w.credit_diagram()
    w.paragraph("Give another team only your second title. Give them one minute to find a shared actor and show both arrows. "
                "A different actor counts if both credits appear in the graph.")
    w.fields(("peer_evidence", "Actor the other team found"), ("verdict", "Did their two credits check out?"))
    w.paragraph("<b>Encore · optional.</b> Two actors can lead to one second film. "
                "Predict what happens to repeated titles if you replace the last line of step 5 with the line below. "
                "Run it and check <b>Table</b>. <b>DISTINCT</b> keeps one copy of each returned title.")
    w.query(["RETURN DISTINCT other.title ORDER BY other.title"])
    w.finish()


if __name__ == "__main__":
    rl_config.useA85 = False  # Store the compressed screenshot directly in the PDF.
    worksheet = Worksheet(OUTPUT)
    first_page(worksheet)
    second_page(worksheet)
    worksheet.pdf.save()
