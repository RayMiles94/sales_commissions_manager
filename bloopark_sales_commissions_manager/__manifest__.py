# -*- coding: utf-8 -*-
{
    'name': "Sales commissions manager",
    'summary': "Sales commissions manager",
    'description': """
        Sales commissions manager
    """,
    'author': "Raouf jabri",
    'website': "https://www.bloopark.de/",
    'category': 'Sales',
    'version': '0.1',
    'depends': ['sale_management'],
    'data': [
        # security
        'security/ir.model.access.csv',
        'security/group.xml',
        # views
        'views/crm_team.xml',
        'views/app_commission.xml',
    ],
    "application": True,
    "auto_install": False
}

