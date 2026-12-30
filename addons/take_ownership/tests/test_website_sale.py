from lxml import html

from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestWebsiteSale(HttpCase):

    def _get_page(self, values):
        product = self.env['product.template'].create({
            'name': 'TO Shop Device',
            'is_published': True,
            **values,
        })
        response = self.url_open(product.website_url)
        response.raise_for_status()
        return html.fromstring(response.content)

    def _text(self, page, css_class):
        nodes = page.xpath(f'//*[contains(@class, "{css_class}")]')
        return ' '.join(' '.join(node.text_content() for node in nodes).split())

    def test_product_page_shows_grade_battery_and_credit(self):
        page = self._get_page({
            'condition_grade': 'b',
            'battery_health': 84,
            'photo_credit': '<p>Photo by Someone</p>',
        })
        self.assertEqual(
            self._text(page, 'o_take_ownership_condition'),
            'Condition B (light wear) Battery health 84%',
        )
        self.assertEqual(
            self._text(page, 'o_take_ownership_photo_credit'), 'Photo by Someone')

    def test_product_page_leaves_out_empty_lines(self):
        page = self._get_page({'condition_grade': 'a'})
        self.assertEqual(
            self._text(page, 'o_take_ownership_condition'), 'Condition A (like new)')
        self.assertFalse(page.xpath('//*[contains(@class, "o_take_ownership_photo_credit")]'))
