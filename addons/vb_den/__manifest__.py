{
    "name": "Phê duyệt văn bản đến (Đề tài 17)",
    "version": "20.0.1.0.0",
    "depends": ["base", "hr", "project"],
    "external_dependencies": {"python": ["pypdf"]},
    "data": [
        "security/vb_den_groups.xml",
        "security/ir.access.csv",
        "data/vb_den_data.xml",
        "views/vb_den_views.xml",
        "views/vb_dashboard_views.xml",
    ],
    "application": True,
    "installable": True,
}
