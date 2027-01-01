# -*- coding: utf-8 -*-
{
    'name': 'Phê duyệt văn bản đến',
    'summary': 'Phê duyệt văn bản đến và giao việc cho đơn vị',
    'author': 'Nhóm 3 - CNTT18-02',
    'version': '20.0.1.0.0',
    'category': 'Productivity/Document Management',
    'license': 'LGPL-3',
    'depends': ['nhan_su', 'quan_ly_van_ban', 'project', 'mail'],
    'data': [
        'security/phe_duyet_security.xml',
        'security/ir.access.csv',
        'views/phe_duyet_views.xml',
    ],
    'installable': True,
    'application': True,
}
