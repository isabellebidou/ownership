from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    condition_grade = fields.Selection(
        selection=[
            ('a', "A (like new)"),
            ('b', "B (light wear)"),
            ('c', "C (visible wear)"),
            ('parts', "Parts (for repair)"),
        ],
        string="Condition Grade",
        compute='_compute_condition_grade',
        store=True,
        readonly=False,
        precompute=True,
        copy=False,
    )
    battery_health = fields.Integer(
        string="Battery Health",
        aggregator=None,  # a sum of percentages means nothing
        help="Percentage from 1 to 100. Leave at 0 if not recorded.",
    )
    photo_credit = fields.Html(
        string="Photo Credit",
        help="Author, license and source of the product photo.",
    )

    _battery_health_range = models.Constraint(
        'CHECK(battery_health >= 0 AND battery_health <= 100)',
        "Battery health must be between 0 and 100.",
    )

    @api.depends('type')
    def _compute_condition_grade(self):
        for template in self:
            if template.type == 'consu':
                template.condition_grade = template.condition_grade
            else:
                template.condition_grade = False
