import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSHEET = ROOT / "lectures/lecture-15/cypher-worksheet.pdf"
QUERIES = (
    "RETURN 'The Matrix'",
    "MATCH (movie:Movie)\n"
    "RETURN movie\n"
    "LIMIT 1",
    "MATCH (movie:Movie)\n"
    'WHERE movie.title = "The Matrix"\n'
    "RETURN movie",
    "MATCH path = (movie:Movie)<-[:ACTED_IN]-(actor:Person)\n"
    'WHERE movie.title = "The Matrix"\n'
    "RETURN path",
    "MATCH path = (movie:Movie)<-[:ACTED_IN]-(actor:Person)\n"
    "-[:ACTED_IN]->(other:Movie)\n"
    'WHERE movie.title = "The Matrix" AND other <> movie\n'
    "RETURN path",
    "RETURN DISTINCT other.title ORDER BY other.title",
    "MATCH path = (follower:User)-[:FOLLOWS]->\n"
    "(account:User {screen_name: 'neo4j'})\n"
    "RETURN path LIMIT 5",
    "MATCH (account:User {screen_name: 'neo4j'})\n"
    "OPTIONAL MATCH (follower:User)-[:FOLLOWS]->(account)\n"
    "WITH account, count(DISTINCT follower) AS followers\n"
    "OPTIONAL MATCH (account)-[:FOLLOWS]->(followed:User)\n"
    "RETURN account.screen_name AS handle, followers,\n"
    "count(DISTINCT followed) AS following",
)


class CypherWorksheetTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("pdftotext"), "Poppler is required to check PDF copy order")
    def test_query_lines_are_contiguous_in_page_layout(self):
        text = subprocess.check_output(["pdftotext", "-layout", WORKSHEET, "-"], text=True)
        lines = "\n" + "\n".join(line.strip() for line in text.splitlines()) + "\n"
        for step, query in enumerate(QUERIES, start=1):
            with self.subTest(step=step):
                self.assertTrue(
                    f"\n{query}\n" in lines,
                    f"The worksheet must present this query on consecutive lines:\n{query}",
                )


if __name__ == "__main__":
    unittest.main()
