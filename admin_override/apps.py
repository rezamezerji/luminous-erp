# admin_override/apps.py
from django.apps import AppConfig

class AdminOverrideConfig(AppConfig):
    name = 'admin_override'            
    verbose_name = 'Admin Override'    

    def ready(self):
        import admin_override.admin_ordering  