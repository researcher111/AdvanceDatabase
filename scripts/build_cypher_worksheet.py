"""Build the Lecture 15 Cypher worksheet. Run with Python and ReportLab."""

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
TWITTER_BROWSER = "https://browser.neo4j.io/?dbms=https%3A%2F%2Ftwitter%40demo.neo4jlabs.com%3A7473&db=twitter"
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
        self.pdf.setSubject("Group practice with the public Neo4j Movies and Twitter databases")
        self.y = 0

    def start(self, number, title, footer="The double-feature challenge"):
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
        c.drawString(LEFT, 24, footer)
        c.drawRightString(RIGHT, 24, f"{number} / 3")

    def rule(self, y):
        self.pdf.setStrokeColor(RULE)
        self.pdf.setLineWidth(.7)
        self.pdf.line(LEFT, y, RIGHT, y)

    def paragraph(self, text, gap=7, size=11, leading=15):
        style = ParagraphStyle("body", fontName="Helvetica", fontSize=size,
                               textColor=INK, leading=leading, alignment=TA_LEFT)
        paragraph = Paragraph(text, style)
        _, height = paragraph.wrap(WIDTH, PAGE_HEIGHT)
        paragraph.drawOn(self.pdf, LEFT, self.y - height)
        self.y -= height + gap

    def heading(self, step, title):
        self.y -= 4
        self.pdf.setFillColor(RUST)
        self.pdf.setFont("Helvetica-Bold", 10)
        self.pdf.drawString(LEFT, self.y - 13, step)
        self.pdf.setFillColor(INK)
        self.pdf.setFont("Times-Bold", 18)
        self.pdf.drawString(LEFT + 22, self.y - 14, title)
        self.y -= 23

    def query(self, lines):
        c = self.pdf
        height = 10 + 13 * len(lines)
        c.setFillColor(CODE_BG)
        c.roundRect(LEFT, self.y - height, WIDTH, height, 4, stroke=0, fill=1)
        text = c.beginText(LEFT + 13, self.y - 15)
        text.setFont("Courier", 11)
        text.setLeading(13)
        text.setFillColor(INK)
        for line in lines:
            text.textLine(line)
        c.drawText(text)
        self.y -= height + 5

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
        self.y -= 34

    def credit_diagram(self, *, worked_example=False):
        """Use the same two acting credits for the worked example and the team's pitch."""
        c = self.pdf
        top = self.y
        c.setLineWidth(.7)
        for x, width in [(LEFT, 92), (LEFT + 153, 125), (LEFT + 339, WIDTH - 339)]:
            c.setStrokeColor(RULE)
            c.roundRect(x, top - 40, width, 40, 4, stroke=1, fill=0)
        if worked_example:
            for center, pattern, name in [
                (LEFT + 46, "(movie:Movie)", "The Matrix"),
                (LEFT + 215.5, "(actor:Person)", "Keanu Reeves"),
                ((LEFT + 339 + RIGHT) / 2, "(other:Movie)", "The Matrix Reloaded"),
            ]:
                c.setFillColor(MUTED)
                c.setFont("Courier", 9)
                c.drawCentredString(center, top - 13, pattern)
                c.setFillColor(INK)
                c.setFont("Times-Bold", 14)
                c.drawCentredString(center, top - 30, name)
        else:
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
    w.paragraph("<b>Teams of 2 or 3 · 20 minutes.</b> Divide the jobs of predicting, running queries, and recording results.", gap=5, leading=14)
    w.paragraph(f'<b>Connect.</b> <a href="{escape(BROWSER)}" color="#28574c"><u>Open the Movies database</u></a>. '
                'On paper, visit <b>demo.neo4jlabs.com</b> and select <b>movies</b>. '
                'Enter <font name="Courier">movies</font> for both username and password. Select <b>Connect</b>. '
                'Wait for <b>movies</b> in the database menu.', gap=5, leading=14)
    w.heading("1", "Make the editor say a title")
    w.paragraph("Run the shaded Cypher query. <b>RETURN</b> tells the database what to show. Compare your result with row 1.", gap=3, leading=13)
    w.query(["RETURN 'The Matrix'"])
    w.first_result_figure()
    w.fields(("echo", "Would this result prove your invented film is in the database? Why?"))
    w.heading("2", "Find one movie in the database")
    w.paragraph("<b>MATCH</b> finds nodes that fit the pattern. Here, <b>movie</b> names a node with the <b>Movie</b> label. "
                "<b>LIMIT 1</b> returns one result. Run the query. In <b>Graph</b>, select the node to read its title.", gap=3, leading=13)
    w.query(["MATCH (movie:Movie)", "RETURN movie", "LIMIT 1"])
    w.fields(("sample_title", "Which title did your team get?"))
    w.heading("3", "Find the film your club booked")
    w.paragraph("Here, <b>WHERE</b> filters by title. Predict the film. Run the query. Select the node to read <b>released</b>.", gap=3, leading=13)
    w.query(["MATCH (movie:Movie)", 'WHERE movie.title = "The Matrix"', "RETURN movie"])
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
    w.credit_diagram(worked_example=True)
    w.paragraph("Read left to right. Trace the first credit back to Reeves. Follow his other credit to the second film. "
                "Reversing the first arrow would ask for a movie that acted in a person. "
                "The test <b>other &lt;&gt; movie</b> requires different film nodes. "
                "Run the query and find this path in <b>Graph</b>.", leading=13, gap=4)
    w.heading("6", "Pitch your double feature")
    w.paragraph("Find another path in <b>Graph</b>. Fill in the actor and second film. For an extra challenge, pick a film outside the Matrix series.")
    w.credit_diagram()
    w.paragraph("Give another team only your second title. Give them one minute to find a shared actor and show both arrows. "
                "A different actor counts if both credits appear in the graph.")
    w.fields(("peer_evidence", "Actor the other team found"), ("verdict", "Did their two credits check out?"))
    w.paragraph("<b>Encore · optional.</b> Two actors can lead to one second film. "
                "Predict what happens to repeated titles if you replace the last line of step 5 with the line below. "
                "Run it and check <b>Table</b>. <b>DISTINCT</b> keeps one copy of each returned title.")
    w.query(["RETURN DISTINCT other.title ORDER BY other.title"])
    w.finish()


def twitter_page(w):
    w.start(3, "Who follows @neo4j?", footer="Twitter graph · Optional workshop preparation")
    w.paragraph("<b>Optional preparation for the next class.</b> An acting credit points from a person to a movie. "
                "A <b>FOLLOWS</b> arrow points from one account to the account it follows. "
                "If you follow @neo4j, which way does your arrow point?")
    w.paragraph("The Twitter demo stores a snapshot centered on @neo4j. A <b>User</b> node represents an account. "
                "A <b>POSTS</b> arrow links an account to a <b>Tweet</b>. A <b>TAGS</b> arrow links a tweet to a <b>Hashtag</b>.")
    w.paragraph(f'<b>Connect.</b> <a href="{escape(TWITTER_BROWSER)}" color="#28574c"><u>Open the Twitter database</u></a>. '
                'On paper, open the Twitter exercise from slide 8 of Lecture 15. '
                'If the browser still shows <b>movies</b>, run <font name="Courier">:server disconnect</font> and reopen the Twitter link. '
                'Use <font name="Courier">twitter</font> for both username and password. Select <b>Connect</b>. '
                'Check that the database menu shows <b>twitter</b>.')
    w.heading("7", "Trace five follower paths")
    w.query(["MATCH path = (follower:User)-[:FOLLOWS]->",
             "             (account:User {screen_name: 'neo4j'})",
             "RETURN path LIMIT 5"])
    w.paragraph("Run the query. Open <b>Graph</b>. Point to the account where the arrows end. "
                "Choose a follower node and read its <b>screen_name</b>. Which line limits how many paths you see?")
    w.heading("8", "Count followers and accounts followed")
    w.paragraph("Predict which total will be larger for @neo4j in this snapshot. Run the query and select <b>Table</b>.")
    w.query(["MATCH (account:User {screen_name: 'neo4j'})",
             "OPTIONAL MATCH (follower:User)-[:FOLLOWS]->(account)",
             "WITH account, count(DISTINCT follower) AS followers",
             "OPTIONAL MATCH (account)-[:FOLLOWS]->(followed:User)",
             "RETURN account.screen_name AS handle, followers,",
             "       count(DISTINCT followed) AS following"])
    w.paragraph("<b>WITH</b> passes the incoming count to the next clause. <b>DISTINCT</b> makes each matching account contribute once per total. "
                "<b>OPTIONAL MATCH</b> keeps @neo4j in the result even if a direction has no matches. That count would be zero.")
    w.fields(("twitter_followers", "Accounts that follow @neo4j"), ("twitter_following", "Accounts that @neo4j follows"))
    w.heading("9", "Reproduce a result")
    w.paragraph("For the discovery hearing, save the query and your two counts. Ask a partner to rerun it. "
                "Have them explain which arrows produced the larger count. How does counting arrows in this snapshot limit your claim?")
    w.fields(("twitter_evidence", "What can your partner conclude about @neo4j in this snapshot?"))
    w.finish()


if __name__ == "__main__":
    rl_config.useA85 = False  # Store the compressed screenshot directly in the PDF.
    worksheet = Worksheet(OUTPUT)
    first_page(worksheet)
    second_page(worksheet)
    twitter_page(worksheet)
    worksheet.pdf.save()
