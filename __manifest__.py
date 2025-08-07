# -*- coding: utf-8 -*-
{
    'name': "purchase_request_system",
    'summary': """
    """,
    'description': """
    """,
    'author': "CDS Solutions SRL",
    'website': "www.cdsegypt.com",
    'contributors': [
        'Ramadan Khalil <rkhalil1990@gmail.com>',
    ],
    'version': '0.1',
    'depends': ['purchase', 'hr', 'product', 'mail'],
    'data': [
        "security/group.xml",
        "security/ir_rule.xml",
        "security/ir.model.access.csv",
        "data/sequence.xml",
        "views/base_menu.xml",
        "views/purchase_request_views.xml",
        "views/hr_department_views.xml",
        "wizard/reject_request_wizard_view.xml"
    ],
    'application': True,
}