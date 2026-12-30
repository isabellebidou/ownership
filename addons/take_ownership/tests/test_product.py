from psycopg2 import IntegrityError

from odoo.tests import Form, tagged
from odoo.tools import mute_logger

from odoo.addons.product.tests.common import ProductCommon


@tagged('post_install', '-at_install')
class TestProduct(ProductCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.phone, cls.laptop, cls.cable = cls.env['product.template'].create([
            {'name': 'TO Phone', 'condition_grade': 'a'},
            {'name': 'TO Laptop', 'condition_grade': 'b'},
            {'name': 'TO Cable', 'condition_grade': 'a'},
        ])

    def test_goods_created_in_code_without_grade(self):
        product = self.env['product.template'].create({'name': 'No grade'})
        self.assertEqual(product.type, 'consu')
        self.assertFalse(product.condition_grade)

    def test_changing_type_clears_grade(self):
        self.phone.type = 'service'
        self.assertFalse(self.phone.condition_grade)

    def test_duplicate_leaves_grade_empty(self):
        self.assertFalse(self.phone.copy().condition_grade)
        self.assertFalse(self.phone.product_variant_id.copy().condition_grade)

    def test_battery_health_range(self):
        self.phone.battery_health = 100
        self.phone.flush_recordset()
        for value in (-1, 101):
            with mute_logger('odoo.sql_db'), self.assertRaises(IntegrityError):
                with self.env.cr.savepoint():
                    self.phone.battery_health = value
                    self.phone.flush_recordset()

    def test_search_and_group_by_grade(self):
        ids = (self.phone + self.laptop + self.cable).ids
        for model, field in (('product.template', 'id'), ('product.product', 'product_tmpl_id')):
            Model = self.env[model]
            domain = [(field, 'in', ids)]
            found = Model.search(domain + [('condition_grade', '=', 'a')])
            templates = found if model == 'product.template' else found.product_tmpl_id
            self.assertEqual(templates, self.phone + self.cable)
            groups = Model._read_group(domain, ['condition_grade'], ['__count'])
            self.assertEqual(dict(groups), {'a': 2, 'b': 1})

    def test_goods_form_requires_grade(self):
        form = Form(self.env['product.template'])
        form.name = 'Goods'
        with self.assertRaises(AssertionError):
            form.save()
        form.condition_grade = 'c'
        self.assertEqual(form.save().condition_grade, 'c')

        form = Form(self.env['product.template'])
        form.name = 'Service'
        form.type = 'service'
        self.assertFalse(form.save().condition_grade)

    def test_new_product_dialog_requires_grade(self):
        view = 'website_sale.product_product_view_form_normalized_website_sale'
        form = Form(self.env['product.product'], view=view)
        form.name = 'Quick goods'
        with self.assertRaises(AssertionError):
            form.save()
        form.condition_grade = 'parts'
        self.assertEqual(form.save().condition_grade, 'parts')

    def test_form_type_change_clears_grade(self):
        with Form(self.phone) as form:
            form.type = 'service'
        self.assertFalse(self.phone.condition_grade)
