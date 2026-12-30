{
    'name': 'Take Ownership',
    'version': '20.0.1.0.0',
    'category': 'Sales',
    'summary': 'Condition grade, battery health and branding for refurbished devices',
    'author': 'Take Ownership',
    'license': 'LGPL-3',
    'depends': ['website_sale'],
    'data': [
        'views/product_views.xml',
        'views/website_sale_templates.xml',
        'views/webclient_templates.xml',
    ],
    'demo': [
        'data/product_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            ('before', 'web/static/src/scss/primary_variables.scss',
             'take_ownership/static/src/scss/brand_variables.scss'),
            'take_ownership/static/src/scss/fonts.scss',
            'take_ownership/static/src/scss/brand.scss',
            'take_ownership/static/src/fields/**/*',
        ],
        # Graph and pivot views are compiled separately
        'web.assets_backend_lazy': [
            ('before', 'web/static/src/scss/primary_variables.scss',
             'take_ownership/static/src/scss/brand_variables.scss'),
        ],
    },
}
