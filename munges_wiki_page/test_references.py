import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup


class ReferenceTest(unittest.TestCase):
    def test_merge_terminal_log(self):
        folder = Path(__file__).resolve().parent
        page = (folder / 'test_cases' / 'issue_6.html').read_text(encoding='utf8')
        log = ('<pre>SQL> alter session set container=plum;</pre>'
               '<pre>SQL> alter system set x=1;</pre>')
        refs = self.render_references(page + log)
        self.assertCountEqual(list(refs.stripped_strings), [
            'Oracle® 12.1 SQL Language Reference', 'ALTER SESSION', 'ALTER SYSTEM'
        ])

    def test_preserve_custom_notes(self):
        manual = '<li><a href="manual.html">Manual</a></li>'
        page = ('<ul id="reference_list"><div>' + manual + '<ul></ul></div>'
                '<div>' + manual + '<p>Read this first</p><ul></ul></div></ul>'
                '<pre>SQL> alter system set x=1;</pre>')
        refs = self.render_references(page)
        self.assertIn('Read this first', list(refs.stripped_strings))

    def render_references(self, page):
        folder = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'merged.html'
            source.write_text(page, encoding='utf8')
            output = subprocess.check_output([
                sys.executable, '-X', 'utf8', str(folder.parent / 'munges_wiki_page.py'),
                str(source)
            ])

        return BeautifulSoup(output.decode('utf8'), 'html.parser').find(id='reference_list')
