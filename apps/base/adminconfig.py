from django.contrib.admin.apps import AdminConfig


class IlmiyAdminConfig(AdminConfig):
    default_site = "apps.base.adminsite.IlmiyAdminSite"
