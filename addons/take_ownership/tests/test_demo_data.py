from odoo.tests import TransactionCase, tagged

BATTERY_DEVICES = (
    'macbook_air_m1', 'thinkpad_t14', 'dell_xps_13',
    'iphone_13_pro', 'pixel_6', 'fairphone_4',
    'ipad_9th_generation', 'galaxy_tab_s8_ultra',
)
ACCESSORIES = ('usb_c_charger_20w', 'airpods_pro')


@tagged('post_install', '-at_install')
class TestDemoData(TransactionCase):

    def _devices(self, names):
        devices = self.env['product.template']
        for name in names:
            devices += self.env.ref(f'take_ownership.product_template_{name}')
        return devices

    def test_ten_devices_are_complete(self):
        devices = self._devices(BATTERY_DEVICES + ACCESSORIES)
        self.assertEqual(len(devices), 10)
        for device in devices:
            with self.subTest(device=device.name):
                self.assertTrue(device.active)
                self.assertTrue(device.is_published)
                self.assertTrue(device.image_1920)
                self.assertGreater(device.list_price, 0)
                self.assertTrue(device.condition_grade)
                self.assertTrue(device.categ_id)
                self.assertTrue(device.public_categ_ids)
                self.assertIn('Photo by', device.photo_credit)

    def test_battery_figures(self):
        for device in self._devices(BATTERY_DEVICES):
            self.assertGreater(device.battery_health, 0, device.name)
        for device in self._devices(ACCESSORIES):
            self.assertEqual(device.battery_health, 0, device.name)

    def test_only_our_products_are_active(self):
        kept = (
            self._devices(BATTERY_DEVICES + ACCESSORIES)
            + self.env.ref('delivery.product_product_delivery').product_tmpl_id
            + self.env.ref('website_sale.product_donation')
        )
        self.assertEqual(self.env['product.template'].search([]), kept)
        self.assertEqual(self.env['product.product'].search([]).product_tmpl_id, kept)
