import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

class Portfolio(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[]; self.links=[]; self.projects=[]; self.assets=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag=='a': self.links.append(a.get('href',''))
        if tag=='article' and a.get('class')=='project': self.projects.append(a.get('data-category'))
        if tag=='script' and 'src' in a: self.assets.append(a['src'])
        if tag=='link' and a.get('rel') in ('stylesheet','icon'): self.assets.append(a['href'])

class TestPortfolio(unittest.TestCase):
    def setUp(self):
        self.p=Portfolio(); self.p.feed(Path('index.html').read_text())
    def test_categories(self):
        self.assertEqual([self.p.projects.count(str(i)) for i in range(6)],[12,7,7,7,5,8])
    def test_navigation(self):
        self.assertEqual(len(self.p.ids),len(set(self.p.ids)))
        for link in self.p.links:
            if link.startswith('#'): self.assertIn(link[1:],self.p.ids)
    def test_assets(self):
        for asset in self.p.assets: self.assertTrue(Path(asset).is_file(),asset)
    def test_dashboard_links(self):
        links=[x for x in self.p.links if urlparse(x).hostname and urlparse(x).hostname.endswith('.streamlit.app')]
        self.assertEqual(len(set(links)),6)
        self.assertTrue(all(x.startswith('https://') for x in links))
    def test_branding(self):
        self.assertIn('Shah Faisal | Finance &amp; Analytics',Path('index.html').read_text())

if __name__=='__main__': unittest.main()
